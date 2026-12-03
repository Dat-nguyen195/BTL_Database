"""Private Serve lifecycle, using a stand-in for the authenticated CLI."""
import json
import sys

import pytest

import demo_host


HOST = "demo.test.ts.net"
ENDPOINT = HOST + ":443"
ORIGIN = "http://127.0.0.1:5000"


def handler():
    return {"TCP": {"443": {"HTTPS": True}}, "Web": {ENDPOINT: {"Handlers": {"/": {"Proxy": ORIGIN}}}}}


def test_serve_allows_other_ports_and_rejects_public_or_occupied_endpoint():
    assert not demo_host.serve_route({"TCP": {"8443": {"HTTPS": True}}}, ENDPOINT, ORIGIN)
    assert demo_host.serve_route({"Foreground": {"demo": handler()}}, ENDPOINT, ORIGIN)
    for config in (handler(), {"AllowFunnel": {ENDPOINT: True}},
                   {"Foreground": {"demo": {**handler(), "AllowFunnel": {ENDPOINT: True}}}},
                   {"Foreground": {"other": handler(), "demo": handler()}}):
        with pytest.raises(demo_host.DemoError):
            demo_host.serve_route(config, ENDPOINT, ORIGIN)


def test_serve_start_twice_stop_twice_and_restart(monkeypatch, tmp_path):
    from src.config import Config

    monkeypatch.setattr(Config, "BACKEND_PORT", 5000)
    monkeypatch.setattr(demo_host, "mysql_identity", lambda config: object())
    monkeypatch.setattr(demo_host, "ensure_flask", lambda *args: None)
    # Keep a real child so stop exercises pidfd and process termination.
    stub = tmp_path / "serve.py"
    stub.write_text("import os,sys,time\nfrom pathlib import Path\n"
                    f"assert sys.argv[1:] == ['serve', '--https=443', {ORIGIN!r}]\n"
                    "Path(__file__).with_suffix('.pid').write_text(str(os.getpid()))\n"
                    "time.sleep(120)\n")
    monkeypatch.setattr(demo_host, "tailscale_cli", lambda: [sys.executable, str(stub)])
    state_path = tmp_path / "tailscale.json"
    mode = "NeedsLogin"
    foreign = False
    monkeypatch.delenv("DEMO_TAILNET_SUFFIX", raising=False)

    def status(cli, *command):
        if command == ("status",):
            return {"BackendState": mode, "Self": {"DNSName": HOST + "."}}
        assert command == ("serve", "status")
        ready = stub.with_suffix(".pid")
        own = (ready.is_file() and state_path.is_file()
               and int(ready.read_text()) == json.loads(state_path.read_text())["pid"])
        return {"Foreground": {"one": handler()}} if foreign or own else {}

    monkeypatch.setattr(demo_host, "ts_status", status)
    with pytest.raises(demo_host.DemoError, match="chưa kết nối"):
        demo_host.start_tailscale(tmp_path, state_path)
    mode = "Running"
    foreign = True
    with pytest.raises(demo_host.DemoError, match="ngoài task"):
        demo_host.start_tailscale(tmp_path, state_path)
    foreign = False
    try:
        demo_host.start_tailscale(tmp_path, state_path)
        state = json.loads(state_path.read_text())
        demo_host.start_tailscale(tmp_path, state_path)
        assert json.loads(state_path.read_text()) == state
        demo_host.stop_demo(state_path)
        assert demo_host.tunnel_handle(state) is None
        demo_host.stop_demo(state_path)
        demo_host.start_tailscale(tmp_path, state_path)
        assert json.loads(state_path.read_text())["pid"] != state["pid"]
    finally:
        demo_host.stop_demo(state_path)


def test_shared_tailnet_requires_group_policy_check(tmp_path, monkeypatch):
    monkeypatch.setattr(demo_host, "mysql_identity", lambda config: None)
    monkeypatch.setattr(demo_host, "ensure_flask", lambda *args: None)
    monkeypatch.setattr(demo_host, "tailscale_cli", lambda: [])
    status = {"BackendState": "Running", "Self": {"DNSName": HOST, "UserID": 1},
              "CurrentTailnet": {"MagicDNSSuffix": "test.ts.net", "MagicDNSEnabled": False},
              "Peer": {str(i): {"UserID": i} for i in range(2, 7)}}
    monkeypatch.setattr(demo_host, "ts_status", lambda *args: status)
    for suffix, reason in (("", "ngoài nhóm"), ("another.ts.net", "tailnet khác"),
                           ("test.ts.net", "MagicDNS")):
        monkeypatch.setenv("DEMO_TAILNET_SUFFIX", suffix)
        with pytest.raises(demo_host.DemoError, match=reason):
            demo_host.start_tailscale(tmp_path, tmp_path / "state.json")
