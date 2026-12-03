import shutil

import pytest
from src.app import create_app


def test_browser_reports_expired_quick_tunnel_session():
    playwright = pytest.importorskip("playwright.sync_api")
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        pytest.skip("Chrome/Chromium is required")

    origin = "https://btl2-test.trycloudflare.com"
    app = create_app({"TESTING": True, "SECRET_KEY": "test-only-tunnel-session"})
    login_attempts = []

    def handle_request(route):
        path = route.request.url.removeprefix(origin)
        if path == "/api/v1/auth/login":
            login_attempts.append(path)
            route.fulfill(status=401, content_type="text/plain", body="Unauthorized")
        else:
            response = app.test_client().get(path)
            response.direct_passthrough = False
            route.fulfill(status=response.status_code, content_type=response.content_type, body=response.data)

    with playwright.sync_playwright() as browser_runtime:
        browser = browser_runtime.chromium.launch(executable_path=chrome, headless=True, args=["--no-sandbox"])
        try:
            page = browser.new_page()
            page.route(origin + "/**", handle_request)
            page.goto(origin + "/")
            page.locator("#login-form [name=TenDangNhap]").fill("player1")
            page.locator("#login-form [name=MatKhau]").fill("test-only")
            page.locator("#login-form button").click()
            playwright.expect(page.locator("#notice")).to_contain_text("Phiên xác minh Cloudflare")
            playwright.expect(page.locator("#login-form")).to_be_visible()
            assert len(login_attempts) == 1
        finally:
            browser.close()
