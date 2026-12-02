"""Two independent browser sessions on the same MySQL fixture."""
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
from threading import Thread

import pytest
from werkzeug.serving import make_server

from src import clock


def test_member_and_guest_complete_browser_flows(app, sql, monkeypatch):
    now = [datetime(2026, 12, 2, 9)]
    monkeypatch.setattr(clock, "now", lambda: now[0])
    pw = pytest.importorskip("playwright.sync_api")
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        pytest.skip("Chrome required")
    server = make_server("127.0.0.1", 0, app, threaded=True)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    base = f"http://127.0.0.1:{server.server_port}"

    def post(page, path, button, status=200):
        filter_response = lambda r: r.url.endswith("/api/v1" + path) and r.request.method == "POST"
        with page.expect_response(filter_response) as captured:
            page.locator(button).click()
        response = captured.value
        assert response.status == status, response.text()
        return response.json()["data"]

    def login(page, username, password):
        page.goto(base)
        page.locator("#login-form [name=TenDangNhap]").fill(username)
        page.locator("#login-form [name=MatKhau]").fill(password)
        post(page, "/auth/login", "#login-form button")
        pw.expect(page.locator("#notice")).to_have_text("Đã đăng nhập.")

    def select_member(page, picker, query, code):
        page.locator(picker + " .member-query").fill(query)
        page.locator(picker + " .member-find").click()
        page.locator(picker + " .member-matches button").click()
        pw.expect(page.locator(picker + " .selected-member")).to_contain_text(code)

    def set_order_item(page, item, count):
        pw.expect(page.locator(f'#order-service option[value={item}]')).to_be_attached()
        page.locator("#order-service").select_option(item)
        page.locator("#order-form [name=SoLuong]").fill(str(count))

    def read_order(page, order):
        page.locator("#read-key").fill(order)
        page.locator("#line-read").click()
        pw.expect(page.locator("#action-order-id")).to_have_value(order)

    try:
        with pw.sync_playwright() as automation:
            browser = automation.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
            cashier, player = [browser.new_context(viewport={"width":1366,"height":768}).new_page() for _ in range(2)]
            login(cashier, "cashier1", "MatKhau123!")
            cashier.locator("#open-members").click()
            for field, value in {"Ho":"Nguyễn", "Ten":"Thử", "SoCCCD":"DEMO-SHARED-A",
                                 "TenDangNhap":"cleandemo", "MatKhau":"DemoTestOnly-1!"}.items():
                cashier.locator(f"#member-create [name={field}]").fill(value)
            member = post(cashier, "/members", "#member-create button", 201)["MaNguoiChoi"]
            pw.expect(cashier.locator("#member-created")).to_contain_text(member)
            login(player, "cleandemo", "DemoTestOnly-1!")
            pw.expect(player.locator("#member-wallet")).to_contain_text("Số dư ví 0 ₫")
            assert player.locator("#member-menu").is_hidden()
            cashier.locator("#open-wallet").click()
            select_member(cashier, "#wallet-member-picker", member, member)
            post(cashier, "/wallet/topups", "#topup-form button:not([type])", 201)
            pw.expect(cashier.locator("#wallet-result")).to_contain_text("100.000 ₫")
            cashier.locator("#open-sessions").click()
            select_member(cashier, "#session-member-picker", "cleandemo", member)
            session = post(cashier, "/sessions", "#session-form button:not([type])", 201)
            player.locator("#refresh-member").click()
            pw.expect(player.locator("#member-session")).to_contain_text(session["MaPhien"])
            player.locator("#member-menu").click()
            set_order_item(player, "DV01", 1)
            player.locator("#cart-add").click()
            set_order_item(player, "DV02", 1)
            player.locator("#cart-add").click()
            player.get_by_label("Số lượng DV02").fill("2")
            player.get_by_label("Số lượng DV02").press("Tab")
            pw.expect(player.locator("#cart-total")).to_contain_text("39.000")
            order = post(player, "/orders", "#order-form button:not([type])", 201)["MaDonHang"]
            pw.expect(player.locator("#line-result")).to_contain_text("39.000")
            assert player.locator("#pay-order").is_disabled()
            cashier.locator("#open-lines").click()
            read_order(cashier, order)
            post(cashier, f"/orders/{order}/accept", "#accept-order")
            player.locator("#member-orders-refresh").click()
            pw.expect(player.locator("#pay-order")).to_be_enabled()
            post(player, f"/orders/{order}/pay", "#pay-order")
            pw.expect(player.locator("#action-result")).to_contain_text("61.000")
            lines = sql("SELECT MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=%s ORDER BY MaDichVu", (order,))
            assert [[x["MaDichVu"], x["SoLuong"], int(x["DonGiaBan"]), int(x["ThanhTien"])] for x in lines] == [
                ["DV01", 1, 15000, 15000], ["DV02", 2, 12000, 24000]]
            assert sql("SELECT COUNT(*) n, SUM(SoTien) amount FROM GIAO_DICH_VI WHERE MaDonHang=%s AND LoaiGiaoDich='TruTienDichVu'", (order,))[0] == {"n": 1, "amount": 39000}
            assert sql("SELECT SoDuVi FROM NGUOI_CHOI WHERE MaTaiKhoan=%s", (member,))[0]["SoDuVi"] == 61000
            now[0] = datetime(2026, 12, 2, 10)
            cashier.locator("#open-sessions").click()
            receipt = post(cashier, f"/sessions/{session['MaPhien']}/close", "#close-form button")["BienLai"]
            assert receipt["TongTienGio"] == 15000 and receipt["HinhThucThanhToan"] == "TruVi"
            assert sql("SELECT TrangThaiMay FROM MAY_TRAM WHERE MaMay=%s", (session["MaMay"],))[0]["TrangThaiMay"] == "AVAILABLE"
            assert sql("SELECT SoDuVi FROM NGUOI_CHOI WHERE MaTaiKhoan=%s", (member,))[0]["SoDuVi"] == 46000

            cashier.locator('[data-new="session-form"]').click()
            cashier.locator("#session-owner").select_option("guest")
            cashier.locator("#session-form [name=TienNapTruoc]").fill("30000")
            guest = post(cashier, "/sessions", "#session-form button:not([type])", 201)
            assert guest["MaNguoiChoi"] is None and guest["TienNapTruoc"] == 30000
            cashier.locator("#open-create").click()
            cashier.locator("#order-machine").select_option(guest["MaPhien"])
            pw.expect(cashier.locator("#order-session-summary")).to_contain_text(guest["MaPhien"])
            set_order_item(cashier, "DV01", 1)
            guest_order = post(cashier, "/orders", "#order-form button:not([type])", 201)["MaDonHang"]
            pw.expect(cashier.locator("#action-order-id")).to_have_value(guest_order)
            post(cashier, f"/orders/{guest_order}/accept", "#accept-order")
            pw.expect(cashier.locator("#order-action-form [name=HinhThucThanhToan]")).to_have_value("TienMat")
            post(cashier, f"/orders/{guest_order}/pay", "#pay-order")
            now[0] = datetime(2026, 12, 2, 11)
            cashier.locator("#open-sessions").click()
            guest_receipt = post(cashier, f"/sessions/{guest['MaPhien']}/close", "#close-form button")["BienLai"]
            assert (guest_receipt["TienNhan"], guest_receipt["TienHoan"], guest_receipt["TongTienGio"]) == (30000, 15000, 15000)
            assert sql("SELECT p.MaMay,p.MaNguoiChoi,d.MaPhien,d.TongTien,d.HinhThucThanhToan FROM DON_GOI_DICH_VU d JOIN PHIEN_SU_DUNG p ON d.MaPhien=p.MaPhien WHERE d.MaDonHang=%s", (guest_order,))[0] == {
                "MaMay":guest["MaMay"], "MaNguoiChoi":None, "MaPhien":guest["MaPhien"], "TongTien":15000, "HinhThucThanhToan":"TienMat"
            }
            assert sql("SELECT COUNT(*) n FROM GIAO_DICH_VI WHERE MaDonHang=%s", (guest_order,))[0]["n"] == 0
            cashier.locator("#logout").click()
            pw.expect(cashier.locator("#login-form")).to_be_visible()
            login(cashier, "admin", "MatKhau123!")
            cashier.locator("#open-members").click()
            for field, value in {"Ten":"Quản lý tạo thử", "SoCCCD":"DEMO-SHARED-B",
                                 "TenDangNhap":"manager_demo", "MatKhau":"TestOnly-Admin1!"}.items():
                cashier.locator(f"#member-create [name={field}]").fill(value)
            manager_created = post(cashier, "/members", "#member-create button", 201)["MaNguoiChoi"]
            assert sql("SELECT SoDuVi FROM NGUOI_CHOI WHERE MaTaiKhoan=%s", (manager_created,))[0]["SoDuVi"] == 0
            evidence = os.getenv("TD_SHARED_EVIDENCE")
            if evidence:
                Path(evidence).write_text(json.dumps({
                    "browser":browser.version, "contexts":2, "manager_created_member":manager_created, "member":member, "member_order":order,
                    "member_session":session["MaPhien"], "member_order_total":39000, "wallet_debits":1,
                    "wallet_before_hour_fee":61000, "wallet_after_hour_fee":46000,
                    "guest_session":guest["MaPhien"], "guest_order":guest_order, "guest_order_total":15000,
                    "guest_machine":guest["MaMay"], "guest_owner":None, "guest_received":30000,
                    "guest_refund":15000, "guest_hour_fee":15000
                }, indent=2) + "\n")
            browser.close()
    finally:
        server.shutdown()
        worker.join(timeout=5)
