"""Cac ket noi socket that toi server dang chay trong test (fixture server nam o tests/conftest.py)."""
import pytest

from tests.socket_client import FamsClient


@pytest.fixture()
def connect(server):
    opened = []

    def _connect() -> FamsClient:
        opened.append(FamsClient(server.port))
        return opened[-1]

    yield _connect
    for client in opened:
        client.close()
