import shutil
import json
import os
from pathlib import Path
from threading import Thread

import pytest
from werkzeug.serving import make_server


def test_browser_area_order_lines_and_daily_revenue(app, sql, db_conn):
    from seed_demo_p12 import apply_seed
    apply_seed(db_conn)
    playwright = pytest.importorskip('playwright.sync_api')
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    if not chrome:
        pytest.skip('Chrome/Chromium is required')
    server = make_server('127.0.0.1', 0, app, threaded=True)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with playwright.sync_playwright() as p:
            browser = p.chromium.launch(executable_path=chrome, headless=True, args=['--no-sandbox'])
            page = browser.new_page(viewport={'width':1366, 'height':768})
            page.goto(f'http://127.0.0.1:{server.server_port}')
            page.locator('#login-form [name=TenDangNhap]').fill('admin')
            page.locator('#login-form [name=MatKhau]').fill('MatKhau123!')
            page.locator('#login-form button').click()
            page.locator('#area-screen').wait_for(state='visible')
            page.locator('#area-form [name=MaKhuVuc]').fill('KV99')
            page.locator('#area-form [name=TenKhuVuc]').fill('Khu demo')
            with page.expect_response(lambda r: r.url.endswith('/areas') and r.request.method == 'POST') as event:
                page.locator('#area-form button[type=submit]').click()
            assert event.value.status == 200
            assert sql("SELECT TenKhuVuc FROM KHU_VUC WHERE MaKhuVuc='KV99'")[0]['TenKhuVuc'] == 'Khu demo'
            page.locator('#areas-list button', has_text='KV99').click()
            assert page.locator('#area-form [name=TenKhuVuc]').input_value() == 'Khu demo'
            page.locator('#area-form [name=TenKhuVuc]').fill('Khu đã sửa')
            with page.expect_response(lambda r: r.url.endswith('/areas/KV99') and r.request.method == 'PATCH') as event:
                page.locator('#area-update').click()
            assert event.value.status == 200
            if os.getenv('TD_P3_SCREENSHOTS'):
                Path(os.environ['TD_P3_SCREENSHOTS']).mkdir(parents=True, exist_ok=True)
                page.locator('#area-screen').screenshot(path=str(Path(os.environ['TD_P3_SCREENSHOTS'])/'area.png'))
            with page.expect_response(lambda r: r.url.endswith('/areas/KV99') and r.request.method == 'DELETE') as event:
                page.locator('#area-delete').click()
            assert event.value.status == 200
            assert not sql("SELECT MaKhuVuc FROM KHU_VUC WHERE MaKhuVuc='KV99'")
            page.locator('#open-create').click()
            page.locator('#order-form [name=KenhDat]').select_option('TaiQuay')
            page.locator('#order-form [name=MaDichVu]').select_option('DV01')
            page.locator('#order-form [name=SoLuong]').fill('1')
            with page.expect_response(lambda r: r.url.endswith('/orders') and r.request.method == 'POST') as event:
                page.locator('#order-form button:not([type])').click()
            assert event.value.status == 201
            key = event.value.json()['data']['MaDonHang']
            page.locator('#line-result .total').wait_for()
            assert page.locator('#area-screen').is_hidden()
            assert page.locator('#order-lines-screen').is_visible()
            assert page.locator('#read-key').input_value() == key
            assert page.url.endswith('#/chi-tiet-don')
            assert page.locator('[data-page]:visible').count() == 1
            assert page.locator('#topup-form').is_hidden()
            page.go_back()
            playwright.expect(page.locator('#order-form')).to_be_visible()
            page.go_forward()
            playwright.expect(page.locator('#order-lines-screen')).to_be_visible()
            page.locator('#line-form [name=MaDichVu]').select_option('DV02')
            page.locator('#line-form [name=SoLuong]').fill('2')
            with page.expect_response(lambda r: r.url.endswith('/lines/DV02')) as event:
                page.locator('#line-form button[type=submit]').click()
            assert event.value.status == 200
            assert sql('SELECT TongTien FROM DON_GOI_DICH_VU WHERE MaDonHang=%s', (key,))[0]['TongTien'] == 39000
            assert len(sql('SELECT MaDichVu FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=%s', (key,))) == 2
            page.locator('#line-form [name=SoLuong]').fill('1')
            with page.expect_response(lambda r: r.url.endswith('/lines/DV02') and r.request.method == 'PATCH') as event:
                page.locator('#line-update').click()
            assert event.value.status == 200
            assert sql('SELECT TongTien FROM DON_GOI_DICH_VU WHERE MaDonHang=%s', (key,))[0]['TongTien'] == 27000
            assert len(sql('SELECT MaDichVu FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=%s', (key,))) == 2
            page.get_by_text('Tổng tiền đơn 27.000 ₫').wait_for()
            if os.getenv('TD_P3_SCREENSHOTS'):
                page.locator('#order-lines-screen').screenshot(path=str(Path(os.environ['TD_P3_SCREENSHOTS'])/'order_lines.png'))
            with page.expect_response(lambda r: r.url.endswith('/lines/DV02') and r.request.method == 'DELETE') as event:
                page.locator('#line-delete').click()
            assert event.value.status == 200
            assert sql('SELECT TongTien FROM DON_GOI_DICH_VU WHERE MaDonHang=%s', (key,))[0]['TongTien'] == 15000
            assert len(sql('SELECT MaDichVu FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=%s', (key,))) == 1
            page.locator('#open-report').click()
            page.locator('#report-form [name=FromDate]').fill('2026-10-20')
            page.locator('#report-form [name=ToDate]').fill('2026-10-22')
            page.locator('#report-form [name=report]').select_option('revenue-daily')
            with page.expect_response(lambda r: '/reports/revenue-daily?' in r.url) as event:
                page.locator('#report-form button').click()
            assert event.value.status == 200 and len(event.value.json()['data']) == 3
            cur = db_conn.cursor()
            cur.callproc('sp_bao_cao_doanh_thu_ngay', ('2026-10-20', '2026-10-22'))
            expected = json.loads(next(cur.stored_results()).fetchone()[0])
            cur.close()
            assert event.value.json()['data'] == expected
            if os.getenv('TD_P3_SCREENSHOTS'):
                page.locator('#report-result').screenshot(path=str(Path(os.environ['TD_P3_SCREENSHOTS'])/'daily_revenue.png'))
            page.locator('#report-form [name=FromDate]').fill('2026-10-22')
            with page.expect_response(lambda r: '/reports/revenue-daily?' in r.url) as event:
                page.locator('#report-form button').click()
            assert event.value.json()['data'] == [expected[-1]]
            playwright.expect(page.locator('#report-result tbody tr')).to_have_count(1)
            page.locator('#open-lines').click()
            page.locator('#accept-order').click()
            playwright.expect(page.locator('#order-lines-screen .status')).to_contain_text('Đơn đã khóa')
            assert page.locator('#line-update').is_disabled()
            for username, can_edit, can_accept in [
                ('cashier1', True, True), ('barista', False, True), ('player1', False, False)
            ]:
                page.locator('#logout').click()
                page.locator('#login-form [name=TenDangNhap]').fill(username)
                page.locator('#login-form [name=MatKhau]').fill('MatKhau123!')
                page.locator('#login-form button').click()
                playwright.expect(page.locator('#notice')).to_have_text('Đã đăng nhập.')
                if username == 'player1':
                    playwright.expect(page.locator('#member-wallet')).to_contain_text('Số dư ví')
                    assert page.locator('#session-form').is_hidden()
                    assert page.locator('#close-form').is_hidden()
                    assert page.locator('#open-machines').is_hidden()
                    assert page.locator('#open-wallet').is_hidden()
                    page.goto(page.url.split('#')[0] + '#/kho')
                    playwright.expect(page.locator('#member-wallet')).to_contain_text('Số dư ví')
                    assert page.locator('#session-form').is_hidden()
                    assert page.locator('#close-form').is_hidden()
                    assert page.locator('#open-machines').is_hidden()
                page.locator('#open-lines').click()
                assert page.locator('#line-form').is_visible() == can_edit
                assert page.locator('#accept-order').is_visible() == can_accept
                assert page.locator('#post-form').is_hidden()
                assert page.locator('#open-areas').is_hidden()
                assert page.locator('[value=revenue-daily]').evaluate('e=>e.hidden && e.disabled'), username
            browser.close()
    finally:
        server.shutdown()
        thread.join(timeout=5)
