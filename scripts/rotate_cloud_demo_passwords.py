"""Rotate demo web passwords on an OCI schema before exposing the site."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import subprocess

from werkzeug.security import generate_password_hash


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", default="quan_net_btl2_vscode")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--socket")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", args.schema):
        parser.error("Invalid schema")
    mysql = ["mysql", "--protocol=socket", "--user=root", "--batch", "--skip-column-names"]
    if args.socket:
        mysql.append("--socket=" + args.socket)
    mysql.append(args.schema)
    raw = subprocess.check_output(mysql + ["-e", "SELECT TenDangNhap FROM TAI_KHOAN"], text=True)
    accounts = raw.splitlines()
    if not {"admin", "player1", "cashier1", "barista"} <= set(accounts):
        parser.error("Missing demo accounts")
    passwords = {name: secrets.token_urlsafe(21) for name in accounts}
    sql = ["START TRANSACTION"]
    for name, password in passwords.items():
        username = name.encode("utf8").hex()
        hashed = generate_password_hash(password).encode("ascii").hex()
        sql.append(f"UPDATE TAI_KHOAN SET MatKhauBam=0x{hashed} WHERE TenDangNhap=CONVERT(0x{username} USING utf8mb4) COLLATE utf8mb4_0900_as_ci")
    sql.append("COMMIT")
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as out:
        json.dump(passwords, out, ensure_ascii=False, indent=2)
        out.write("\n")
    try:
        subprocess.run(mysql, input=";\n".join(sql) + ";\n", text=True, check=True)
    except BaseException:
        args.output.unlink()
        raise
    print(f"Đã đổi mật khẩu {len(passwords)} tài khoản web. Lưu riêng tại {args.output}.")


if __name__ == "__main__":
    main()
