"""Server: tiep nhan nhieu client, dang nhap theo ket noi, phan quyen, loi, khong dung thu vien web."""
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from app.socket_server.registry import COMMANDS
from app.socket_server.server import SocketServer, local_ipv4

SERVER_DIR = Path(__file__).resolve().parents[2]


def _wait(condition, seconds=5):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.02)
    return False


def test_server_knows_the_address_of_each_client(server, connect):
    client = connect()
    assert client.ok("KIEM_TRA_KET_NOI")["ip_client"] == "127.0.0.1"
    [conn] = server.connections()
    assert (conn.ip, conn.port) == client.sock.getsockname()


def test_many_clients_are_served_at_the_same_time(server, connect):
    clients = [connect() for _ in range(20)]
    assert _wait(lambda: len(server.connections()) == 20)
    barrier, answers = threading.Barrier(20), []

    def work(client):
        barrier.wait()
        for _ in range(10):
            answers.append(client.ok("KIEM_TRA_KET_NOI")["server"])

    threads = [threading.Thread(target=work, args=(c,)) for c in clients]
    [t.start() for t in threads]
    [t.join(timeout=20) for t in threads]
    assert answers == ["FAMS"] * 200
    clients[0].close()
    assert _wait(lambda: len(server.connections()) == 19)


def test_one_idle_client_does_not_block_the_others(connect):
    connect()                                    # ket noi roi im lang
    half = connect()
    half.sock.sendall(b"FAMS\x00")               # gui do dang mot goi tin
    assert connect().ok("KIEM_TRA_KET_NOI")["server"] == "FAMS"


def test_login_belongs_to_one_connection_only(seed, connect):
    lecturer, stranger = connect(), connect()
    assert lecturer.login("gv1@test.local", "gv123")["role"] == "lecturer"
    assert lecturer.ok("THONG_TIN_TAI_KHOAN")["full_name"] == "GV Mot"
    assert stranger.error("THONG_TIN_TAI_KHOAN") == "unauthorized"


def test_wrong_password_and_account_lock(seed, connect):
    client = connect()
    for _ in range(5):
        assert client.error("DANG_NHAP", {"email": "gv1@test.local", "password": "sai"}) == "unauthorized"
    assert client.error("DANG_NHAP", {"email": "gv1@test.local", "password": "gv123"}) == "too_many_requests"


def test_roles_are_enforced(seed, connect):
    student = connect()
    student.login("sv1@test.local", "sv123")
    for command in ("LICH_DAY_HOM_NAY", "DANH_SACH_PHIEN", "DONG_PHIEN"):
        assert student.error(command, {"session_id": 1}) == "forbidden"


def test_every_command_except_the_public_ones_needs_a_login(connect):
    client = connect()
    public = {name for name, cmd in COMMANDS.items() if cmd.public}
    assert public == {"KIEM_TRA_KET_NOI", "DANG_NHAP", "KHOI_PHUC_PHIEN", "LAM_MOI_PHIEN",
                      "QUEN_MAT_KHAU", "DAT_LAI_MAT_KHAU"}
    for name in COMMANDS.keys() - public:
        assert client.error(name, {}) == "unauthorized"


def test_errors_keep_the_connection_usable(seed, connect):
    client = connect()
    assert client.error("KHONG_CO_LENH_NAY") == "unknown_command"
    assert client.error("DANG_NHAP", {"email": "gv1@test.local"}) == "validation_error"
    assert client.error("DANG_NHAP", "khong phai doi tuong") == "validation_error"
    assert client.login("gv1@test.local", "gv123")["access_token"]


def test_resume_refresh_and_logout(seed, connect):
    first = connect()
    token = first.login("gv1@test.local", "gv123")
    first.close()

    second = connect()                            # rot mang roi noi lai: khong can mat khau
    second.ok("KHOI_PHUC_PHIEN", {"access_token": token["access_token"]})
    assert second.ok("THONG_TIN_TAI_KHOAN")["email"] == "gv1@test.local"
    renewed = connect()
    fresh = renewed.ok("LAM_MOI_PHIEN", {"refresh_token": token["refresh_token"]})
    assert renewed.ok("THONG_TIN_TAI_KHOAN")["email"] == "gv1@test.local"
    assert connect().error("LAM_MOI_PHIEN", {"refresh_token": token["refresh_token"]}) == "unauthorized"

    second.ok("DANG_XUAT", {})
    assert second.error("THONG_TIN_TAI_KHOAN") == "unauthorized"
    assert connect().error("KHOI_PHUC_PHIEN", {"access_token": token["access_token"]}) == "unauthorized"
    assert fresh["access_token"] != token["access_token"]


def test_changing_the_password_logs_out_other_connections(seed, connect):
    mine, other = connect(), connect()
    mine.login("gv1@test.local", "gv123")
    other.login("gv1@test.local", "gv123")
    mine.ok("DOI_MAT_KHAU", {"current_password": "gv123", "new_password": "MatKhauMoi#1"})
    assert mine.ok("THONG_TIN_TAI_KHOAN")["email"] == "gv1@test.local"
    assert other.error("THONG_TIN_TAI_KHOAN") == "unauthorized"


def test_login_is_audited_with_the_client_ip(seed, connect, db_session):
    from app.db import models
    connect().login("gv1@test.local", "gv123")
    log = db_session.query(models.AuditLog).filter_by(action="auth.login").one()
    assert (log.actor_email, log.ip) == ("gv1@test.local", "127.0.0.1")


def test_packet_log_never_contains_passwords_or_tokens(seed, connect, packets):
    client = connect()
    token = client.login("gv1@test.local", "gv123")
    client.ok("KIEM_TRA_KET_NOI")
    assert _wait(lambda: len(packets) == 2)
    assert (packets[0].command, packets[0].email, packets[0].ok) == ("DANG_NHAP", "gv1@test.local", True)
    shown = packets[0].request + packets[0].response
    for secret in ("gv123", token["access_token"], token["refresh_token"]):
        assert secret not in shown


def test_web_browser_gets_no_answer(server, connect):
    browser = socket.create_connection(("127.0.0.1", server.port), timeout=5)
    browser.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n")
    try:
        assert browser.recv(100) == b""           # server dong ket noi, khong tra loi HTTP
    except ConnectionResetError:
        pass
    browser.close()
    assert connect().ok("KIEM_TRA_KET_NOI")["server"] == "FAMS"


def test_busy_port_is_reported_and_stop_frees_it(server):
    other = SocketServer("127.0.0.1", server.port)
    with pytest.raises(OSError):
        other.start()
    assert not other.running
    server.stop()
    other.start()
    assert other.running
    other.stop()


def test_restart_on_the_same_port_while_clients_are_connected(seed, server, connect):
    """Dung roi khoi dong lai giua buoi demo: cong cu dung lai duoc ngay, client noi lai bang token."""
    client = connect()
    token = client.login("gv1@test.local", "gv123")
    port = server.port
    server.stop()
    server.start()
    assert server.port == port
    again = connect()
    again.ok("KHOI_PHUC_PHIEN", {"access_token": token["access_token"]})
    assert again.ok("THONG_TIN_TAI_KHOAN")["email"] == "gv1@test.local"


def test_connection_events(db_session):
    events = []
    srv = SocketServer("127.0.0.1", 0, on_connection=events.append)
    srv.start()
    try:
        browser = socket.create_connection(("127.0.0.1", srv.port), timeout=5)
        address = "%s:%s" % browser.getsockname()
        browser.sendall(b"GET / HTTP/1.1\r\n\r\n")
        assert _wait(lambda: len(events) == 2)
        browser.close()
    finally:
        srv.stop()
    assert [(e.address, e.opened) for e in events] == [(address, True), (address, False)]
    assert events[1].reason.startswith("goi tin sai dinh dang")


def test_stop_disconnects_clients(server, connect):
    client = connect()
    client.ok("KIEM_TRA_KET_NOI")
    server.stop()
    assert server.connections() == [] and client.sock.recv(1) == b""


def test_local_addresses_are_ipv4_without_loopback():
    for ip in local_ipv4():
        socket.inet_aton(ip)
        assert not ip.startswith("127.")


def test_server_process_loads_no_web_library():
    code = ("import sys, socket_main\n"
            "web = {'fastapi', 'starlette', 'uvicorn', 'slowapi', 'httpx', 'http.server', 'websockets'}\n"
            "print(sorted(web & set(sys.modules)))")
    result = subprocess.run([sys.executable, "-W", "ignore", "-c", code], cwd=SERVER_DIR,
                            capture_output=True, text=True, timeout=120)
    assert result.stdout.strip() == "[]", result.stdout + result.stderr[-2000:]
