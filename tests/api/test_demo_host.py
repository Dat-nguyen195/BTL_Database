"""Safety properties of the laptop launcher and its private probe."""
import os
from types import SimpleNamespace

import demo_host
import pytest
from src.config import Config
from src.db import get_db_connection
from src.demo_health import PATH, database_identity, proof


def test_demo_health_authentication_and_mysql_identity(client, db_conn):
    key = client.application.config["SECRET_KEY"]
    nonce = "a" * 32
    assert client.get(PATH).status_code == 404
    assert client.get(PATH, headers={"X-BTL2-Nonce": nonce, "X-BTL2-Proof": "0" * 64}).status_code == 404
    response = client.get(PATH, headers={
        "X-BTL2-Nonce": nonce, "X-BTL2-Proof": proof(key, "probe", nonce)
    })
    with get_db_connection() as app_conn:
        identity = database_identity(app_conn)
    assert identity[1] == db_conn.database
    assert response.json == {"proof":proof(key, "ready", nonce, str(Config.PROJECT_ROOT), identity)}


def test_rejects_blank_invalid_or_wildcard_addresses(tmp_path, monkeypatch):
    monkeypatch.setattr(demo_host, "ROOT", tmp_path)
    invitees = tmp_path / ".demo-host-emails"
    for wrong in ("", "name", "*@example.com", "a@example.com, bad"):
        invitees.write_text(wrong)
        with pytest.raises(demo_host.DemoError, match="email hợp lệ"):
            demo_host.invitees()
    invitees.write_text("First@example.com, first@example.com\nsecond@example.org")
    assert demo_host.invitees() == ["first@example.com", "second@example.org"]


def test_tunnel_requires_version_with_email_protection(monkeypatch):
    monkeypatch.setattr(demo_host.shutil, "which", lambda _: "/tmp/cloudflared")
    monkeypatch.setattr(demo_host.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(
        returncode=0, stdout="--url http://localhost:8080"))
    with pytest.raises(demo_host.DemoError, match="--allowed-mail"):
        demo_host.checked_cloudflared()


def test_reused_tunnel_warns_when_saved_invitees_change(tmp_path, monkeypatch):
    invite_file = tmp_path / ".demo-host-emails"
    invite_file.write_text("Demo.Test@example.org\n")
    args = "cloudflared\0--allowed-mail\0demo.test@example.org\0"
    monkeypatch.setattr(demo_host, "ROOT", tmp_path)
    real_read_text = demo_host.Path.read_text

    def read_text(path, *args_for_read, **kwargs):
        if str(path) == "/proc/1/cmdline":
            return args
        return real_read_text(path, *args_for_read, **kwargs)

    monkeypatch.setattr(demo_host.Path, "read_text", read_text)
    demo_host.check_saved_invitees(1)
    invite_file.write_text("demotest@example.org\n")
    with pytest.raises(demo_host.DemoError, match="Danh sách email đã đổi"):
        demo_host.check_saved_invitees(1)


def test_stop_ignores_stale_boot_and_pid_reuse(tmp_path):
    import json
    state = tmp_path / "tunnel.json"
    for boot in ("older-boot", demo_host.boot_id()):
        state.write_text(json.dumps({"pid":os.getpid(), "boot":boot, "start":"0"}))
        demo_host.stop_demo(state)
        assert not state.exists()
