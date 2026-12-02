"""Export a consistent demo snapshot or restore it into a fresh local MySQL schema."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import tempfile
import zipfile

SCHEMA_VERSION = "BTL2 P3 + 02_members"
IDENTIFIER = re.compile(r"[A-Za-z0-9_]{1,64}")
DEFINER = re.compile(
    rb"(?m)^(?:/\*!\d{5} )?CREATE(?: /\*!\d{5})? DEFINER=`[^`\r\n]+`@`[^`\r\n]+`"
    rb"|(?m:^/\*!\d{5} DEFINER=`[^`\r\n]+`@`[^`\r\n]+`)"
)


def identifier(value):
    if not IDENTIFIER.fullmatch(value):
        raise argparse.ArgumentTypeError("Dùng tối đa 64 ký tự ASCII, chữ số hoặc dấu gạch dưới.")
    return value


def command(binary, args):
    options = [binary]
    if args.login_path:
        options.append("--login-path=" + args.login_path)
    if args.socket:
        options += ["--protocol=socket", "--socket=" + args.socket]
    else:
        options += ["--protocol=tcp", "--host=" + args.host, "--port=" + str(args.port)]
    if args.user:
        options.append("--user=" + args.user)
    return options + ["--default-character-set=utf8mb4"]


def query(args, sql):
    return subprocess.check_output(
        command("mysql", args) + ["--batch", "--skip-column-names", "--execute", sql], text=True
    ).strip()


def schema_counts(args, database):
    return query(args, f"""
        SELECT (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA='{database}'
                  AND TABLE_TYPE='BASE TABLE'),
               (SELECT COUNT(*) FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA='{database}'),
               (SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA='{database}'),
               (SELECT COUNT(*) FROM information_schema.TABLE_CONSTRAINTS
                  WHERE CONSTRAINT_SCHEMA='{database}' AND CONSTRAINT_TYPE='FOREIGN KEY'),
               (SELECT COUNT(*) FROM information_schema.STATISTICS WHERE TABLE_SCHEMA='{database}'),
               (SELECT COUNT(*) FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA='{database}'
                  AND ROUTINE_NAME='sp_tao_hoi_vien')
    """).split("\t")


def export_snapshot(args):
    archive = args.output
    archive.parent.mkdir(parents=True, exist_ok=True)
    if archive.exists():
        raise ValueError(f"Tệp đã tồn tại: {archive}")
    start = datetime.now(timezone.utc).isoformat(timespec="seconds")
    version = query(args, "SELECT VERSION()")
    counts = schema_counts(args, args.schema)
    if counts[0] != "23" or counts[-1] != "1":
        raise ValueError("Schema nguồn cần đủ 23 bảng và migration 02_members.")
    with tempfile.TemporaryDirectory(dir=archive.parent) as tmp:
        temp = Path(tmp)
        with (temp / "snapshot.sql").open("wb") as out:
            subprocess.run(command("mysqldump", args) + [
                "--single-transaction", "--quick", "--skip-lock-tables", "--no-tablespaces",
                "--set-gtid-purged=OFF", "--column-statistics=0", "--routines", "--triggers",
                "--hex-blob", args.schema
            ], stdout=out, check=True)
        dump = (temp / "snapshot.sql").read_bytes()
        metadata = {"snapshot_at_utc": start, "mysql_version": version,
                    "schema_version": SCHEMA_VERSION, "source_schema": args.schema,
                    "object_counts": counts, "sql_sha256": hashlib.sha256(dump).hexdigest()}
        # Exclusive create and mode 0600 for a snapshot containing login hashes.
        fd = os.open(archive, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(fd, "wb") as file, zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as bundle:
                bundle.write(temp / "snapshot.sql", "snapshot.sql")
                bundle.writestr("metadata.json", json.dumps(metadata, indent=2))
        except Exception:
            archive.unlink()
            raise
    print(f"Đã lưu {archive} · UTC {start} · MySQL {version} · {SCHEMA_VERSION}")


def grants(args, database, username, password, lab=False):
    host = "localhost"
    account = f"'{username}'@'{host}'"
    if lab:
        statements = [
            f"GRANT INSERT ON `{database}`.PHIEN_SU_DUNG TO {account}",
            f"GRANT INSERT ON `{database}`.DON_GOI_DICH_VU TO {account}",
            f"GRANT INSERT, UPDATE, DELETE ON `{database}`.CHI_TIET_GOI_DICH_VU TO {account}",
            f"GRANT INSERT, UPDATE, DELETE ON `{database}`.BIEN_LAI_TIEN_MAY TO {account}",
            f"GRANT UPDATE ON `{database}`.MAY_TRAM TO {account}",
        ]
    else:
        statements = [f"GRANT INSERT ON `{database}`.`{table}` TO {account}" for table in
                      ("DON_GOI_DICH_VU", "CHI_TIET_GOI_DICH_VU", "PHIEU_KHO", "CHI_TIET_PHIEU_KHO")]
    sql = [f"CREATE USER {account} IDENTIFIED BY '{password}'",
           f"GRANT SELECT, EXECUTE ON `{database}`.* TO {account}", *statements]
    # Keep generated passwords out of process arguments.
    subprocess.run(command("mysql", args), input=";\n".join(sql) + ";\n", text=True, check=True)


def rebind_definers(dump):
    def replace(match):
        prefix = match.group().split(b"DEFINER=", 1)[0]
        return prefix + b"DEFINER=CURRENT_USER"
    return DEFINER.sub(replace, dump)


def restore_snapshot(args):
    with zipfile.ZipFile(args.archive) as bundle:
        metadata = json.loads(bundle.read("metadata.json"))
        dump = bundle.read("snapshot.sql")
    if metadata["schema_version"] != SCHEMA_VERSION or hashlib.sha256(dump).hexdigest() != metadata["sql_sha256"]:
        raise ValueError("Phiên bản hoặc SHA-256 của snapshot không khớp.")
    datetime.fromisoformat(metadata["snapshot_at_utc"])
    token = secrets.token_hex(5)
    database = args.schema or ("quan_net_offline_" + datetime.now().strftime("%Y%m%d") + "_" + token)
    config = args.config or Path.home() / ".btl2" / f"{database}.env"
    config.parent.mkdir(parents=True, exist_ok=True)
    if config.exists():
        raise ValueError(f"Tệp cấu hình đã tồn tại: {config}")
    # No IF NOT EXISTS. On collision stop before any existing table can be touched.
    query(args, f"CREATE DATABASE `{database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs")
    try:
        subprocess.run(command("mysql", args) + [database], input=rebind_definers(dump), check=True)
        if schema_counts(args, database) != metadata["object_counts"]:
            raise ValueError("Số bảng/routine/trigger/FK/cột chỉ mục sau khôi phục khác nguồn.")
        app, lab = "btl2_app_" + token, "btl2_lab_" + token
        app_password, lab_password = secrets.token_hex(24), secrets.token_hex(24)
        grants(args, database, app, app_password)
        grants(args, database, lab, lab_password, lab=True)
        fd = os.open(config, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as file:
            file.write(f"APP_MODE=Local\nSNAPSHOT_AT={metadata['snapshot_at_utc']}\n"
                       f"DB_HOST=127.0.0.1\nDB_PORT={args.port}\nDB_NAME={database}\n"
                       f"DB_USER={app}\nDB_PASSWORD={app_password}\n"
                       f"SECRET_KEY={secrets.token_hex(32)}\nSESSION_COOKIE_SECURE=false\n"
                       f"SQLTOOLS_LAB_USER={lab}\nSQLTOOLS_LAB_PASSWORD={lab_password}\n")
    except Exception:
        print(f"Đã tạo schema {database} nhưng khôi phục chưa hoàn tất. Dùng schema mới khi chạy lại.")
        raise
    print(f"Đã khôi phục {database}. Cấu hình riêng lưu tại {config}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="operation", required=True)
    export = subs.add_parser("export")
    export.add_argument("--schema", type=identifier, required=True)
    export.add_argument("--output", type=Path, required=True)
    restore = subs.add_parser("restore")
    restore.add_argument("archive", type=Path)
    restore.add_argument("--schema", type=identifier)
    restore.add_argument("--config", type=Path)
    for sub in (export, restore):
        sub.add_argument("--login-path")
        sub.add_argument("--user")
        sub.add_argument("--host", default="127.0.0.1")
        sub.add_argument("--port", type=int, default=3306)
        sub.add_argument("--socket")
    args = parser.parse_args()
    if args.operation == "restore" and args.host not in {"127.0.0.1", "localhost", "::1"}:
        parser.error("Chọn MySQL local để khôi phục.")
    try:
        (export_snapshot if args.operation == "export" else restore_snapshot)(args)
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
