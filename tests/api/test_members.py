"""Member creation is atomic and staff-only under the app's normal runtime grants."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from werkzeug.security import check_password_hash


def login(client, username, password="MatKhau123!"):
    csrf = client.get("/api/v1/auth/csrf").get_json()["data"]["CsrfToken"]
    response = client.post("/api/v1/auth/login", json={"TenDangNhap": username, "MatKhau": password},
                           headers={"X-CSRF-Token": csrf})
    assert response.status_code == 200
    return response.get_json()["data"]


def write(client, token, path, body):
    return client.post("/api/v1" + path, json=body, headers={"X-CSRF-Token": token})


def test_member_roles_duplicates_and_rollback(client, sql):
    sample = {"TenDangNhap":"é_demo", "SoCCCD":"DEMO-ONLY-1", "Ho":"Nguyễn", "Ten":"Thử", "MatKhau":"TestOnly-1234!"}
    for user in ["player1", "barista"]:
        token = login(client, user)["CsrfToken"]
        assert write(client, token, "/members", sample).status_code == 403
        assert client.get("/api/v1/members?q=TK02").status_code == 403
    assert not sql("SELECT MaTaiKhoan FROM TAI_KHOAN WHERE TenDangNhap=%s", (sample["TenDangNhap"],))
    token = login(client, "cashier1")["CsrfToken"]
    reply = write(client, token, "/members", {**sample, "TenDangNhap":"  e\u0301_demo  "})
    assert reply.status_code == 201, reply.text
    member = reply.get_json()["data"]
    assert member["TenDangNhap"] == "é_demo" and member["SoDuVi"] == 0 and member["HoTen"] == "Nguyễn Thử"
    key = member["MaNguoiChoi"]
    db = sql("""SELECT t.MatKhauBam,t.MaNhomND,n.SoDuVi,n.SoCCCD
                FROM TAI_KHOAN t JOIN NGUOI_CHOI n USING(MaTaiKhoan) WHERE t.MaTaiKhoan=%s""", (key,))[0]
    assert db["SoDuVi"] == 0 and db["MaNhomND"] == "HoiVien"
    assert check_password_hash(db["MatKhauBam"], sample["MatKhau"])
    assert client.get("/api/v1/members?q=" + key).get_json()["data"] == [
        {"MaNguoiChoi":key, "TenDangNhap":"é_demo", "HoTen":"Nguyễn Thử"}]
    assert not sql("SELECT MaTaiKhoan FROM NHAN_VIEN WHERE MaTaiKhoan=%s", (key,))
    token = login(client, "admin")["CsrfToken"]
    taken_name = write(client, token, "/members", {**sample, "TenDangNhap":"É_DEMO", "SoCCCD":"DEMO-ONLY-2"})
    assert (taken_name.status_code, taken_name.get_json()["error"]["code"]) == (409, "DUPLICATE_USERNAME")
    assert not sql("SELECT MaTaiKhoan FROM NGUOI_CHOI WHERE SoCCCD='DEMO-ONLY-2'")
    taken_cccd = write(client, token, "/members", {**sample, "TenDangNhap":"rollback_me"})
    assert (taken_cccd.status_code, taken_cccd.get_json()["error"]["code"]) == (409, "DUPLICATE_CCCD")
    assert not sql("SELECT MaTaiKhoan FROM TAI_KHOAN WHERE TenDangNhap='rollback_me'")
    assert write(client, token, "/members", {**sample, "TenDangNhap":"manager_member", "SoCCCD":"DEMO-ONLY-2"}).status_code == 201
    identity = login(client, "é_demo", sample["MatKhau"])
    assert identity["roles"] == ["NguoiChoi"]
    assert client.get("/api/v1/wallets/" + key).get_json()["data"]["SoDuVi"] == 0


def test_owned_session_and_double_payment(app, client, sql):
    staff = login(client, "cashier1")["CsrfToken"]
    session = {"MaPhien":"SHARED_PLAYER", "MaMay":"M01", "MaNguoiChoi":"TK02", "HinhThucDangNhap":"TraTruoc", "TienNapTruoc":0}
    assert write(client, staff, "/sessions", session).status_code == 201
    order = {"MaDonHang":"SHARED_ORDER", "KenhDat":"TaiMay", "MaPhien":session["MaPhien"],
             "Lines":[{"MaDichVu":"DV01","SoLuong":1},{"MaDichVu":"DV02","SoLuong":2}]}
    other = login(client, "player2")["CsrfToken"]
    assert write(client, other, "/orders", order).status_code == 403
    assert not sql("SELECT MaDonHang FROM DON_GOI_DICH_VU WHERE MaDonHang='SHARED_ORDER'")
    owner = login(client, "player1")["CsrfToken"]
    assert write(client, owner, "/sessions", {**session, "MaMay":"M02", "MaPhien":"DENIED"}).status_code == 403
    assert not sql("SELECT MaPhien FROM PHIEN_SU_DUNG WHERE MaPhien='DENIED'")
    order_url = "/orders/SHARED_ORDER"
    assert write(client, owner, "/orders", order).status_code == 201
    assert write(client, owner, "/orders", order).get_json()["meta"]["replayed"]
    assert sql("SELECT COUNT(*) n FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='SHARED_ORDER'")[0]["n"] == 2
    assert sql("SELECT SoLuongTon FROM DICH_VU WHERE MaDichVu='DV02'")[0]["SoLuongTon"] == 100
    staff = login(client, "cashier1")["CsrfToken"]
    assert write(client, staff, order_url + "/accept", {}).status_code == 200
    assert sql("SELECT SoLuongTon FROM DICH_VU WHERE MaDichVu='DV02'")[0]["SoLuongTon"] == 98
    other = login(client, "player2")["CsrfToken"]
    method = {"HinhThucThanhToan":"TruVi"}
    assert client.get("/api/v1" + order_url).status_code == 403
    assert write(client, other, order_url + "/pay", method).status_code == 403
    assert sql("SELECT COUNT(*) n FROM GIAO_DICH_VI WHERE MaDonHang='SHARED_ORDER'")[0]["n"] == 0
    barrier = Barrier(2)

    def pay():
        with app.test_client() as browser:
            csrf = login(browser, "player1")["CsrfToken"]
            barrier.wait(timeout=10)
            response = write(browser, csrf, order_url + "/pay", method)
            assert response.status_code == 200, response.text
            return response.get_json()["meta"]["replayed"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: pay(), range(2))) == [False, True]
    assert sql("SELECT SoDuVi FROM NGUOI_CHOI WHERE MaTaiKhoan='TK02'")[0]["SoDuVi"] == 61000
    assert sql("SELECT COUNT(*) n FROM GIAO_DICH_VI WHERE MaDonHang='SHARED_ORDER'")[0]["n"] == 1
    assert sql("SELECT SoLuongTon FROM DICH_VU WHERE MaDichVu='DV02'")[0]["SoLuongTon"] == 98


def test_order_rejects_missing_closed_session_and_discontinued_menu(client, sql):
    staff = login(client, "cashier1")["CsrfToken"]
    session = {"MaPhien":"SHARED_CLOSED", "MaMay":"M01", "MaNguoiChoi":"TK02",
               "HinhThucDangNhap":"TraTruoc", "TienNapTruoc":0}
    assert write(client, staff, "/sessions", session).status_code == 201
    assert write(client, staff, "/sessions/SHARED_CLOSED/close",
                 {"HinhThucThanhToan":"TruVi", "TienNhan":0}).status_code == 200
    member = login(client, "player1")["CsrfToken"]
    payload = {"MaDonHang":"DENIED_ORDER", "KenhDat":"TaiMay",
               "Lines":[{"MaDichVu":"DV01", "SoLuong":1}]}
    assert write(client, member, "/orders", payload).status_code == 422
    assert write(client, member, "/orders", {**payload, "MaPhien":"SHARED_CLOSED"}).status_code == 409
    staff = login(client, "cashier1")["CsrfToken"]
    sql("UPDATE DICH_VU SET TrangThaiKinhDoanh='NgungKinhDoanh' WHERE MaDichVu='DV01'")
    assert write(client, staff, "/orders", {**payload, "KenhDat":"TaiQuay"}).status_code == 422
    assert not sql("SELECT MaDonHang FROM DON_GOI_DICH_VU WHERE MaDonHang='DENIED_ORDER'")
    assert sql("SELECT SoLuongTon FROM DICH_VU WHERE MaDichVu='DV01'")[0]["SoLuongTon"] == 50
