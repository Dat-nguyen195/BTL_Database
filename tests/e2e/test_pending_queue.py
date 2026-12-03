"""Exercise the live cashier queue in Chrome against the regular MySQL fixture."""
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
from threading import Barrier, Thread
from time import monotonic

import pytest
from werkzeug.serving import make_server

from src import clock
from src.services import order_service


def test_cashier_pending_queue_in_two_browser_sessions(app, sql, monkeypatch):
    pw = pytest.importorskip("playwright.sync_api")
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        pytest.skip("Chrome required")

    now = [datetime(2026, 12, 2, 16)]
    monkeypatch.setattr(clock, "now", lambda: now[0])
    original_accept = order_service.accept_order
    barrier = Barrier(2)

    def concurrent_accept(key, actor):
        if key == "QUEUE_RACE":
            barrier.wait(timeout=8)
        return original_accept(key, actor)

    monkeypatch.setattr(order_service, "accept_order", concurrent_accept)
    server = make_server("127.0.0.1", 0, app, threaded=True)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    origin = f"http://127.0.0.1:{server.server_port}"
    pending_path = "/api/v1/orders/queue/pending"

    login_wait = 0.0

    def login(page, name):
        nonlocal login_wait
        page.goto(origin)
        if name == "player1" and os.environ.get("TD_QUEUE_IDLE_LOGIN") == "1":
            page.locator("#login-form button").wait_for()
            started = monotonic()
            page.wait_for_timeout(300_000)
            login_wait = monotonic() - started
            assert login_wait >= 300
        page.locator("#login-form [name=TenDangNhap]").fill(name)
        page.locator("#login-form [name=MatKhau]").fill("MatKhau123!")
        page.locator("#login-form button").click()
        pw.expect(page.locator("#notice")).to_have_text("Đã đăng nhập.")

    def response_for(path):
        return lambda response: response.url.endswith("/api/v1" + path) and response.request.method == "POST"

    def row(page, key):
        return page.locator(f'#pending-orders tr[data-order="{key}"]')

    def api_post(page, path, payload):
        token = page.request.get(origin + "/api/v1/auth/csrf").json()["data"]["CsrfToken"]
        response = page.request.post(origin + "/api/v1" + path, data=payload, headers={"X-CSRF-Token": token})
        assert response.ok, response.text()
        return response.json()["data"]

    def create_counter_order(page, key, item, count):
        return api_post(page, "/orders", {
            "MaDonHang": key, "KenhDat": "TaiQuay",
            "Lines": [{"MaDichVu": item, "SoLuong": count}],
        })

    def order_in_db(key):
        return sql("SELECT TrangThaiPhucVu, TongTien FROM DON_GOI_DICH_VU WHERE MaDonHang=%s", (key,))[0]

    def stock():
        return sql("SELECT SoLuongTon FROM DICH_VU WHERE MaDichVu='DV01'")[0]["SoLuongTon"]

    try:
        with pw.sync_playwright() as automation:
            browser = automation.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
            cashier, player, second_cashier = [
                browser.new_context(viewport={"width": 1366, "height": 900}).new_page() for _ in range(3)
            ]
            login(second_cashier, "dual_user")
            pw.expect(second_cashier.locator("#pending-load-status")).to_have_text("Chưa có đơn chờ tiếp nhận")
            manager = app.test_client()
            token = manager.get("/api/v1/auth/csrf").json["data"]["CsrfToken"]
            response = manager.post("/api/v1/auth/login", json={"TenDangNhap": "admin", "MatKhau": "MatKhau123!"},
                                    headers={"X-CSRF-Token": token})
            assert response.status_code == 200
            assert manager.get(pending_path).status_code == 200
            create_counter_order(second_cashier, "pending", "DV02", 1)
            assert second_cashier.request.get(origin + "/api/v1/orders/pending").status == 200
            api_post(second_cashier, "/orders/pending/accept", {})
            create_counter_order(second_cashier, "QUEUE_A", "DV02", 1)
            api_post(second_cashier, "/sessions", {
                "MaPhien": "QUEUE_SESSION", "MaMay": "M02", "MaNguoiChoi": "TK02",
                "HinhThucDangNhap": "TraTruoc", "TienNapTruoc": 0,
            })
            now[0] = datetime(2026, 12, 2, 16, 1)
            login(cashier, "cashier1")
            pw.expect(row(cashier, "QUEUE_A")).to_be_visible()
            assert row(cashier, "pending").count() == 0
            row(cashier, "QUEUE_A").locator("button.pick").click()
            pw.expect(cashier.locator("#action-order-id")).to_have_value("QUEUE_A")
            cashier.locator("#read-key").fill("QUEUE_NOT_FOUND")
            pw.expect(cashier.locator("#action-order-id")).to_have_value("")
            pw.expect(cashier.locator("#accept-order")).to_be_disabled()
            row(cashier, "QUEUE_A").locator("button.pick").click()
            pw.expect(cashier.locator("#action-order-id")).to_have_value("QUEUE_A")
            cashier.locator("#line-form [name=SoLuong]").fill("7")

            login(player, "player1")
            assert player.request.get(origin + pending_path).status == 403
            player.locator("#member-menu").click()
            player.locator("#order-service").select_option("DV01")
            player.locator("#order-form [name=SoLuong]").fill("2")
            stock_before = stock()
            with player.expect_response(response_for("/orders")) as created:
                player.locator("#order-form button:not([type])").click()
            response = created.value
            observed_at = monotonic()
            assert response.status == 201
            key = response.json()["data"]["MaDonHang"]
            pw.expect(row(cashier, key)).to_contain_text("30.000", timeout=5000)
            elapsed = monotonic() - observed_at
            assert elapsed <= 5, f"Đơn xuất hiện sau {elapsed:.2f}s"
            pw.expect(row(cashier, key)).to_contain_text("M02")
            pw.expect(row(cashier, key)).to_contain_text("Tại máy")
            pw.expect(cashier.locator("#line-result")).to_contain_text("QUEUE_A")
            pw.expect(cashier.locator("#action-order-id")).to_have_value("QUEUE_A")
            pw.expect(cashier.locator("#line-form [name=SoLuong]")).to_have_value("7")
            pw.expect(player.locator("#line-result")).to_contain_text("30.000")
            assert player.locator("#pending-queue").is_hidden()
            assert player.request.get(origin + "/api/v1/orders?TrangThaiPhucVu=MoiDat").json()["meta"]["total"] == 1
            first_page = cashier.request.get(origin + pending_path + "?pageSize=1").json()
            assert first_page["meta"]["total"] == 2
            assert [order["MaDonHang"] for order in first_page["data"]] == ["QUEUE_A"]
            second_page = cashier.request.get(origin + pending_path + "?pageSize=1&page=2").json()
            assert [order["MaDonHang"] for order in second_page["data"]] == [key]
            assert order_in_db(key) == {"TrangThaiPhucVu": "MoiDat", "TongTien": 30000}
            assert stock() == stock_before

            evidence_path = os.getenv("TD_QUEUE_EVIDENCE_DIR")
            evidence = Path(evidence_path) if evidence_path else None
            if evidence:
                evidence.mkdir(parents=True, exist_ok=True)
                player.screenshot(path=str(evidence / "player1-moi-dat.png"))
                cashier.screenshot(path=str(evidence / "cashier1-don-cho.png"))

            with cashier.expect_response(response_for(f"/orders/{key}/accept")) as accepted:
                row(cashier, key).locator("[data-pending-accept]").click()
            assert accepted.value.status == 200
            pw.expect(row(cashier, key)).to_have_count(0)
            pw.expect(cashier.locator("#action-order-id")).to_have_value(key)
            pw.expect(cashier.locator("#line-result")).to_contain_text("Đã tiếp nhận")
            assert order_in_db(key) == {"TrangThaiPhucVu": "DaTiepNhan", "TongTien": 30000}
            assert order_in_db("QUEUE_A")["TrangThaiPhucVu"] == "MoiDat"
            assert stock() == stock_before - 2
            player.locator("#member-orders-refresh").click()
            pw.expect(player.locator("#line-result")).to_contain_text("Đã tiếp nhận")
            pw.expect(player.locator("#line-result")).to_contain_text(key)

            # Both Chrome requests reach the normal service before either transaction starts.
            create_counter_order(second_cashier, "QUEUE_RACE", "DV01", 2)
            stock_before_race = stock()
            with cashier.expect_response(response_for("/orders/QUEUE_RACE/accept")) as first, \
                 second_cashier.expect_response(response_for("/orders/QUEUE_RACE/accept")) as second:
                row(cashier, "QUEUE_RACE").locator("[data-pending-accept]").click()
                row(second_cashier, "QUEUE_RACE").locator("[data-pending-accept]").click()
            assert first.value.status == second.value.status == 200
            assert sorted([first.value.json()["meta"]["replayed"], second.value.json()["meta"]["replayed"]]) == [False, True]
            assert stock() == stock_before_race - 2

            create_counter_order(second_cashier, "QUEUE_SHORT", "DV01", 100)
            with cashier.expect_response(response_for("/orders/QUEUE_SHORT/accept")) as shortage:
                row(cashier, "QUEUE_SHORT").locator("[data-pending-accept]").click()
            assert shortage.value.status == 409
            assert shortage.value.json()["error"]["code"] == "INSUFFICIENT_STOCK"
            pw.expect(cashier.locator("#pending-action-status")).to_contain_text("Không đủ số lượng hàng tồn kho")
            pw.expect(row(cashier, "QUEUE_SHORT")).to_be_visible()
            assert order_in_db("QUEUE_SHORT")["TrangThaiPhucVu"] == "MoiDat"
            assert stock() == stock_before_race - 2

            cashier.route("**/orders/queue/pending?**", lambda request: request.abort("internetdisconnected"))
            pw.expect(cashier.locator("#pending-load-status")).to_contain_text("Không tải được danh sách đơn chờ")
            pw.expect(row(cashier, "QUEUE_SHORT")).to_be_visible()
            cashier.unroute("**/orders/queue/pending?**")
            pw.expect(cashier.locator("#pending-load-status")).to_have_text("")

            calls = []
            cashier.on("request", lambda request: calls.append(request.url) if pending_path in request.url else None)
            cashier.locator("#open-wallet").click()
            pw.expect(cashier.locator("#topup-form")).to_be_visible()
            request_count = len(calls)
            cashier.wait_for_timeout(2400)  # More than one polling interval.
            assert len(calls) == request_count
            with cashier.expect_request(lambda request: pending_path in request.url):
                cashier.locator("#open-lines").click()
            cashier.locator("#logout").click()
            pw.expect(cashier.locator("#login-form")).to_be_visible()
            request_count = len(calls)
            cashier.wait_for_timeout(2400)
            assert len(calls) == request_count

            if evidence:
                (evidence / "results.json").write_text(json.dumps({
                    "mysql": sql("SELECT VERSION() AS version")[0]["version"],
                    "browser": browser.version, "order": key,
                    "player_login_wait_seconds": round(login_wait, 3),
                    "seconds_to_appear": round(elapsed, 3), "total": 30000,
                    "mysql_status_before": "MoiDat", "mysql_status_after": "DaTiepNhan",
                    "dv01_before": stock_before, "dv01_after": stock_before - 2,
                    "concurrent_replay": [False, True], "stock_after_race": stock_before_race - 2,
                    "stock_error": "INSUFFICIENT_STOCK", "player_queue_http": 403,
                    "polling_stops_on_navigation_and_logout": True
                }, ensure_ascii=False, indent=2) + "\n")
            browser.close()
    finally:
        server.shutdown()
        worker.join(timeout=5)
