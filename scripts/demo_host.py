"""Turn the project's email-protected Quick Tunnel on or off (Linux)."""
import argparse
from contextlib import suppress
import fcntl
import getpass
from hashlib import sha256
import hmac
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import select
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/backend"))

LOOPBACK = "127.0.0.1"
URL = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com\b")
METRICS = re.compile(r"Starting metrics server on 127\.0\.0\.1:(\d+)/metrics")
EMAIL = re.compile(r"[A-Za-z0-9_%+!#$&'=^\x60{}~/-]+(?:\.[A-Za-z0-9_%+!#$&'=^\x60{}~/-]+)*@"
                   r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}")


class DemoError(Exception):
    pass


def invitees():
    private = ROOT / ".demo-host-emails"
    if private.is_file():
        raw = private.read_text(encoding="utf-8")
    elif sys.stdin.isatty():
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                raw = getpass.getpass("Email được phép (cách nhau bằng dấu phẩy; nhập ẩn): ")
            except getpass.GetPassWarning as error:
                raise DemoError("Terminal không nhập ẩn được. Dùng tệp riêng .demo-host-emails.") from error
    else:
        raise DemoError("Chạy trong terminal tương tác hoặc tạo tệp riêng .demo-host-emails.")
    addresses = list(dict.fromkeys(re.split(r"[\s,;]+", raw.strip().lower())))
    if not all(EMAIL.fullmatch(address) and len(address) <= 254 for address in addresses):
        raise DemoError("Cần ít nhất một email hợp lệ. Nhập các địa chỉ cụ thể, phân cách bằng dấu phẩy.")
    return addresses


def request(port, path, headers=None):
    conn = http.client.HTTPConnection(LOOPBACK, port, timeout=3)
    try:
        conn.request("GET", path, headers=headers or {})
        response = conn.getresponse()
        return response.status, response.read(4096)
    finally:
        conn.close()


def verify_flask(port, identity, key):
    from src.demo_health import PATH, proof
    nonce = secrets.token_hex(16)
    try:
        status, data = request(port, PATH, {
            "X-BTL2-Nonce": nonce, "X-BTL2-Proof": proof(key, "probe", nonce)
        })
        signature = json.loads(data).get("proof", "")
        if status == 503 and signature == proof(key, "database-unavailable", nonce):
            raise DemoError("Flask BTL2 không kết nối được MySQL. Kiểm tra cấu hình đang nạp rồi chạy lại Flask.")
        return status == 200 and hmac.compare_digest(signature, proof(key, "ready", nonce, str(ROOT), identity))
    except (OSError, http.client.HTTPException, ValueError, TypeError, AttributeError):
        return False


def checked_docker(*args):
    try:
        command = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=45)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise DemoError("Không gọi được Docker. Kiểm tra Docker CLI và Docker Engine.") from error
    if command.returncode:
        raise DemoError("Docker không thực hiện được lệnh. Kiểm tra quyền Docker, Docker Engine và tên container.")
    return command.stdout


def mysql_identity(config):
    from src.demo_health import database_identity
    from src.db import get_db_connection
    from src.errors import AppError
    if config.DB_HOST != LOOPBACK:
        raise DemoError("DB_HOST cần là 127.0.0.1 cho chế độ laptop demo.")
    container = os.getenv("DEMO_MYSQL_CONTAINER", "btl2-vscode-mysql")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", container):
        raise DemoError("Tên container MySQL không hợp lệ.")
    checked_docker("info", "--format", "{{.ServerVersion}}")
    state = json.loads(checked_docker("inspect", "--type", "container", container))[0]
    bindings = state["HostConfig"]["PortBindings"].get("3306/tcp") or []
    if bindings != [{"HostIp": LOOPBACK, "HostPort": str(config.DB_PORT)}]:
        raise DemoError(f"Container {container} cần ánh xạ MySQL đúng 127.0.0.1:{config.DB_PORT} → 3306.")
    if not state["State"]["Running"]:
        print(f"Đang khởi động container {container}…", flush=True)
        checked_docker("start", container)
    deadline = time.monotonic() + 40
    # Connector diagnostics are replaced by a short stage-specific message.
    while True:
        try:
            conn = get_db_connection()
            try:
                return database_identity(conn)
            finally:
                conn.close()
        except AppError as error:
            if time.monotonic() >= deadline:
                raise DemoError("MySQL chưa sẵn sàng hoặc tài khoản ứng dụng/schema trong .env không khớp.") from error
            time.sleep(1)


def ensure_flask(config, identity, storage):
    port = config.BACKEND_PORT
    if config.BACKEND_HOST != LOOPBACK or not config.SECRET_KEY:
        raise DemoError("Đặt BACKEND_HOST=127.0.0.1 và cấu hình SECRET_KEY trong .env.")
    with socket.socket() as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            listener.bind((LOOPBACK, port))
        except OSError as error:
            if verify_flask(port, identity, config.SECRET_KEY):
                print(f"Dùng lại Flask tại http://{LOOPBACK}:{port}.", flush=True)
                return
            raise DemoError(f"Cổng {port} đang bận. Nếu Flask BTL2 mở từ bản cũ, dừng lượt chạy đó rồi bật lại. "
                            "Nếu là ứng dụng khác, giải phóng cổng hoặc chỉnh BACKEND_PORT trong .env.") from error
    with (storage / "flask.log").open("wb") as log:
        child = subprocess.Popen([sys.executable, str(ROOT / "apps/backend/run.py")],
                                 cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log,
                                 stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(30):
        if child.poll() is not None:
            break
        if verify_flask(port, identity, config.SECRET_KEY):
            print(f"Đã khởi động Flask tại http://{LOOPBACK}:{port}.", flush=True)
            return
        time.sleep(0.4)
    if child.poll() is None:
        child.terminate()
    raise DemoError("Flask không sẵn sàng. Kiểm tra dependency trong venv và log local: " + str(storage / "flask.log"))


def process_start(pid):
    tail = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    return tail[19]


def boot_id():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def tunnel_handle(state):
    if not isinstance(state, dict) or state.get("boot") != boot_id():
        return None
    fd = None
    try:
        fd = os.pidfd_open(state["pid"])
        if process_start(state["pid"]) == state["start"] and not select.select([fd], [], [], 0)[0]:
            return fd
    except (FileNotFoundError, ProcessLookupError):
        pass
    if fd is not None:
        os.close(fd)
    return None


def saved_state(path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text())
    except (ValueError, OSError) as error:
        raise DemoError("Không đọc được trạng thái tunnel riêng. Kiểm tra " + str(path)) from error


def ready(port):
    try:
        return request(port, "/ready")[0] == 200
    except (OSError, http.client.HTTPException):
        return False


def checked_cloudflared():
    binary = shutil.which("cloudflared") or shutil.which(str(Path.home() / ".local/bin/cloudflared"))
    if not binary:
        raise DemoError("Thiếu cloudflared trong PATH hoặc ~/.local/bin. Cài bản Cloudflare có --allowed-mail rồi mở lại VS Code.")
    result = subprocess.run([binary, "tunnel", "--help"], capture_output=True, text=True, timeout=10)
    if result.returncode or "--allowed-mail" not in result.stdout:
        raise DemoError("cloudflared thiếu --allowed-mail. Cập nhật từ Cloudflare trước khi bật link.")
    return binary


def check_saved_invitees(pid):
    if not (ROOT / ".demo-host-emails").is_file():
        return
    args = Path(f"/proc/{pid}/cmdline").read_text().split("\0")
    running = {value for flag, value in zip(args, args[1:]) if flag == "--allowed-mail"}
    if running != set(invitees()):
        raise DemoError("Danh sách email đã đổi. Chạy Tắt link demo rồi Bật máy chủ demo để áp dụng.")


def open_tunnel(binary, addresses, port, storage, state_path):
    config = storage / "quick-tunnel.yml"
    config.write_text("{}\n", encoding="utf-8")
    origin = f"http://{LOOPBACK}:{port}"
    flags = [part for address in addresses for part in ("--allowed-mail", address)]
    private_env = {name: value for name, value in os.environ.items() if name in
                   {"PATH", "HOME", "LANG", "SSL_CERT_FILE", "SSL_CERT_DIR"}}
    with tempfile.TemporaryFile(dir=storage) as output:
        child = subprocess.Popen(
            [binary, "tunnel", "--config", str(config), "--no-autoupdate", "--metrics",
             f"{LOOPBACK}:0", "--url", origin, *flags],
            stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
            env=private_env, start_new_session=True,
        )
        committed = False
        try:
            start = process_start(child.pid)
            position, contents = 0, ""
            deadline = time.monotonic() + 45
            while child.poll() is None and time.monotonic() < deadline:
                chunk = os.pread(output.fileno(), 16384, position)
                position += len(chunk)
                contents = (contents + chunk.decode(errors="replace"))[-32768:]
                url, metrics = URL.search(contents), METRICS.search(contents)
                if url and metrics and "Your protected quick Tunnel has been created" in contents:
                    if ready(int(metrics[1])):
                        state = {"pid": child.pid, "start": start, "boot": boot_id(),
                                 "url": url[0], "metrics": int(metrics[1]), "origin": origin}
                        pending = state_path.with_suffix(".tmp")
                        pending.write_text(json.dumps(state), encoding="utf-8")
                        pending.replace(state_path)
                        committed = True
                        return state["url"]
                time.sleep(0.25)
            raise DemoError("Tunnel bảo vệ email chưa sẵn sàng. Kiểm tra Internet và cloudflared rồi thử lại.")
        finally:
            if not committed and child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()


def start_demo(storage, state_path):
    from src.config import Config
    state = saved_state(state_path)
    fd = tunnel_handle(state)
    if fd is not None:
        os.close(fd)
    identity = mysql_identity(Config)
    ensure_flask(Config, identity, storage)
    if fd is not None:
        if state["origin"] != f"http://{LOOPBACK}:{Config.BACKEND_PORT}":
            raise DemoError("Tunnel hiện dùng cổng khác. Tắt link rồi bật lại với cấu hình mới.")
        check_saved_invitees(state["pid"])
        if not ready(state["metrics"]):
            raise DemoError("Tunnel đang mất kết nối. Kiểm tra Internet hoặc tắt link và bật lại.")
        print("Link HTTPS đang hoạt động:", state["url"])
        return
    state_path.unlink(missing_ok=True)
    binary = checked_cloudflared()
    addresses = invitees()
    url = open_tunnel(binary, addresses, Config.BACKEND_PORT, storage, state_path)
    print("Link HTTPS cho nhóm:", url, flush=True)


def stop_demo(state_path):
    fd = tunnel_handle(saved_state(state_path))
    if fd is None:
        state_path.unlink(missing_ok=True)
        print("Không có link demo đang chạy.")
        return
    try:
        with suppress(ProcessLookupError):
            signal.pidfd_send_signal(fd, signal.SIGTERM)
        if not select.select([fd], [], [], 12)[0]:
            raise DemoError("Tunnel chưa dừng. Chờ vài giây rồi chạy lại lệnh tắt.")
        state_path.unlink(missing_ok=True)
        print("Đã tắt link demo. Flask và MySQL vẫn chạy trên laptop.")
    finally:
        os.close(fd)


def interrupted(signum, frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "stop"))
    args = parser.parse_args()
    os.umask(0o077)
    signal.signal(signal.SIGTERM, interrupted)
    project = sha256(os.fsencode(ROOT)).hexdigest()[:16]
    base = Path(os.getenv("XDG_RUNTIME_DIR") or Path.home() / ".cache")
    storage = base / ("btl2-demo-" + project)
    try:
        storage.mkdir(mode=0o700, parents=True, exist_ok=True)
        if storage.is_symlink() or storage.stat().st_uid != os.getuid() or storage.stat().st_mode & 0o077:
            raise DemoError("Thư mục trạng thái tunnel cần thuộc người dùng hiện tại và có quyền 0700.")
        with (storage / "lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            state_path = storage / "tunnel.json"
            if args.action == "start":
                start_demo(storage, state_path)
            else:
                stop_demo(state_path)
    except (DemoError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"BTL2 demo: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "\nĐã hủy thao tác.\n")


if __name__ == "__main__":
    main()
