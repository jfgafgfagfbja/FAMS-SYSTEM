"""Server socket chay that tren 127.0.0.1 (cong do he dieu hanh chon) + client TCP toi gian."""
import itertools
import socket

import pytest
from sqlalchemy.orm import sessionmaker

from app.core.transport import ReceivedFile
from app.socket_server import commands  # noqa: F401
from app.socket_server.packet import encode, read_packet
from app.socket_server.registry import reset_rate_limits
from app.socket_server.server import SocketServer


class FamsClient:
    def __init__(self, port: int):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=10)
        self._ids = itertools.count(1)

    def send(self, command, data=None, files=()):
        """Gui mot lenh, tra ve (chuoi tra loi, tep tra loi)."""
        number = next(self._ids)
        self.sock.sendall(encode({"ma": number, "lenh": command, "du_lieu": data},
                                 [ReceivedFile(name, content) for name, content in files]))
        packet = read_packet(self.sock)
        assert packet.text["ma"] == number and packet.text["lenh"] == command
        return packet.text, packet.files

    def ok(self, command, data=None, files=()):
        text, _ = self.send(command, data, files)
        assert text["trang_thai"] == "OK", text
        return text["du_lieu"]

    def error(self, command, data=None, files=()):
        text, _ = self.send(command, data, files)
        assert text["trang_thai"] == "LOI", text
        return text["ma_loi"]

    def login(self, email, password):
        return self.ok("DANG_NHAP", {"email": email, "password": password})

    def close(self):
        self.sock.close()


@pytest.fixture()
def packets():
    return []


@pytest.fixture()
def server(db_session, packets):
    reset_rate_limits()
    # Moi lenh mot Session rieng tren cung giao dich cua test (duoc cuon lai khi test xong).
    factory = sessionmaker(bind=db_session.connection(), autoflush=False,
                           join_transaction_mode="create_savepoint")
    srv = SocketServer("127.0.0.1", 0, session_factory=factory, on_packet=packets.append)
    srv.start()
    yield srv
    srv.stop()


@pytest.fixture()
def connect(server):
    opened = []

    def _connect() -> FamsClient:
        opened.append(FamsClient(server.port))
        return opened[-1]

    yield _connect
    for client in opened:
        client.close()
