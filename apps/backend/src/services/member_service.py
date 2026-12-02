"""Create and look up members using the existing account and player tables."""
import secrets

from werkzeug.security import generate_password_hash
from src.auth import require_roles, transaction_identity
from src.db import get_db_connection
from src.errors import InvalidInputError
from src.repositories import user_repo
from src.services.auth_service import normalize_username
from src.services.transaction import run_in_transaction
from src.validation import fields, text


def find_members(query, actor):
    require_roles(actor, "ThuNgan", "QuanLy")
    query = text(query, "q", 50).strip()
    if not query:
        raise InvalidInputError("Nhập mã hội viên hoặc tên đăng nhập.")
    conn = get_db_connection()
    try:
        return user_repo.find_members(conn, normalize_username(query))
    finally:
        conn.close()


def create_member(data, actor):
    require_roles(actor, "ThuNgan", "QuanLy")
    required = {"Ten", "SoCCCD", "TenDangNhap", "MatKhau"}
    fields(data, required | {"Ho", "TenDem"}, required)
    username = normalize_username(text(data["TenDangNhap"], "TenDangNhap", 50))
    last = text(data.get("Ho", ""), "Ho", 30).strip() or None
    middle = text(data.get("TenDem", ""), "TenDem", 40).strip() or None
    given = text(data["Ten"], "Ten", 30).strip()
    cccd = text(data["SoCCCD"], "SoCCCD", 20).strip()
    password = text(data["MatKhau"], "MatKhau", 1024)
    if not all((username, given, cccd, password.strip())):
        raise InvalidInputError("Tên, CCCD, tên đăng nhập và mật khẩu là bắt buộc.")
    password_hash = generate_password_hash(password)
    code = "HV" + secrets.token_hex(7)[:13].upper()

    def action(conn):
        identity = transaction_identity(conn, actor)
        require_roles(identity, "ThuNgan", "QuanLy")
        cursor = conn.cursor()
        try:
            cursor.callproc("sp_tao_hoi_vien", (
                code, username, password_hash, last, middle, given, cccd, identity["MaTaiKhoan"]
            ))
        finally:
            cursor.close()
        return {"MaNguoiChoi": code, "TenDangNhap": username, "SoDuVi": 0,
                "HoTen": " ".join(part for part in (last, middle, given) if part)}

    return run_in_transaction(action)
