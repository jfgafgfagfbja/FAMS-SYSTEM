"""Server TCP: mo socket lang nghe tai dia chi IP + cong, tiep nhan ket noi, moi client mot luong.

Trinh tu dung cac buoc co ban cua lap trinh socket:

    1. socket()   tao socket TCP (AF_INET, SOCK_STREAM)
    2. bind()     gan socket vao dia chi IP va cong phuc vu
    3. listen()   bat dau lang nghe
    4. accept()   nhan mot client -> he dieu hanh tra ve socket RIENG cho client do
    5. recv()     luong cua client doc goi tin (chuoi / tep)
    6. xu ly      registry.execute() goi dung ham nghiep vu
    7. sendall()  tra goi tin ket qua ve client, quay lai buoc 5
    8. close()    client ngat hoac server dung
"""
import itertools
import json
import logging
import select
import socket
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime

from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.socket_server import registry
from app.socket_server.packet import PacketError, encode, read_packet

logger = logging.getLogger("fams.socket")

MAX_CLIENTS = 200
BACKLOG = 50
IO_TIMEOUT_SECONDS = 30      # dang doc/ghi do mot goi ma qua lau thi bo ket noi
_POLL_SECONDS = 0.5          # chu ky kiem tra co lenh dung server khong
# Noi dung nhay cam khong bao gio hien tren cua so hay ghi nhat ky.
_HIDDEN_KEYS = {"password", "current_password", "new_password", "otp", "access_token", "refresh_token"}
_MAX_SHOWN_CHARS = 4000


@dataclass
class Connection:
    """Mot client dang ket noi: dia chi, socket rieng va trang thai dang nhap."""
    id: int
    sock: socket.socket
    ip: str
    port: int
    connected_at: datetime = field(default_factory=datetime.now)
    packets: int = 0
    login: registry.Login = field(default_factory=registry.Login)

    @property
    def address(self) -> str:
        return f"{self.ip}:{self.port}"


@dataclass(frozen=True)
class PacketLog:
    """Mot luot yeu cau - tra loi, de cua so server va nhat ky hien thi."""
    at: datetime
    address: str
    email: str
    command: str
    text_bytes: int
    file_bytes: int
    ok: bool
    summary: str
    elapsed_ms: float
    request: str
    response: str


@dataclass(frozen=True)
class ConnectionLog:
    """Server vua tiep nhan hoac vua dong mot ket noi."""
    at: datetime
    address: str
    email: str
    opened: bool
    reason: str = ""


class SocketServer:
    """on_change: goi khi danh sach client hoac trang thai thay doi. on_packet: goi sau moi goi tin.
    on_connection: goi khi tiep nhan / dong mot ket noi. Tat ca duoc goi tu luong cua client - ben nhan tu dua ve luong giao dien neu can."""

    def __init__(self, host: str, port: int, *,
                 session_factory: Callable[[], Session] = SessionLocal,
                 on_change: Callable[[], None] = lambda: None,
                 on_packet: Callable[[PacketLog], None] = lambda log: None,
                 on_connection: Callable[[ConnectionLog], None] = lambda log: None):
        self.host, self.port = host, port
        self._session_factory = session_factory
        self._on_change, self._on_packet, self._on_connection = on_change, on_packet, on_connection
        self._listener: socket.socket | None = None
        self._stopping = threading.Event()
        self._accept_thread: threading.Thread | None = None
        self._ids = itertools.count(1)
        self._lock = threading.Lock()
        self._connections: dict[int, Connection] = {}
        self._threads: dict[int, threading.Thread] = {}

    # ---------------- Bat / tat ----------------

    @property
    def running(self) -> bool:
        return self._listener is not None

    def connections(self) -> list[Connection]:
        with self._lock:
            return list(self._connections.values())

    def start(self) -> None:
        """Mo socket phuc vu. Nem OSError neu cong dang bi chuong trinh khac chiem."""
        if self.running:
            return
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            # Windows: SO_REUSEADDR cho phep 2 chuong trinh cung chiem mot cong -> dung co doc quyen.
            option = socket.SO_EXCLUSIVEADDRUSE if sys.platform == "win32" else socket.SO_REUSEADDR
            listener.setsockopt(socket.SOL_SOCKET, option, 1)
            listener.bind((self.host, self.port))
            listener.listen(BACKLOG)
        except OSError:
            listener.close()
            raise
        listener.settimeout(_POLL_SECONDS)
        self.port = listener.getsockname()[1]      # port 0 -> he dieu hanh tu chon cong trong
        self._stopping.clear()
        self._listener = listener
        self._accept_thread = threading.Thread(target=self._accept_loop, args=(listener,),
                                               name="fams-accept", daemon=True)
        self._accept_thread.start()
        logger.info("Dang lang nghe tai %s:%s", self.host, self.port)
        self._on_change()

    def stop(self) -> None:
        listener, self._listener = self._listener, None
        if listener is None:
            return
        self._stopping.set()
        if self._accept_thread:
            self._accept_thread.join(timeout=5)
        listener.close()
        with self._lock:
            threads = list(self._threads.values())
        for thread in threads:
            thread.join(timeout=5)
        logger.info("Server da dung")
        self._on_change()

    # ---------------- Tiep nhan ket noi ----------------

    def _accept_loop(self, listener: socket.socket) -> None:
        while not self._stopping.is_set():
            try:
                sock, (ip, port) = listener.accept()
            except socket.timeout:
                continue
            except OSError:
                if not self._stopping.is_set():
                    logger.exception("Loi khi tiep nhan ket noi")
                    time.sleep(_POLL_SECONDS)
                continue
            with self._lock:
                if len(self._connections) >= MAX_CLIENTS:
                    logger.warning("Tu choi %s:%s - da du %s client", ip, port, MAX_CLIENTS)
                    sock.close()
                    continue
                conn = Connection(next(self._ids), sock, ip, port)
                thread = threading.Thread(target=self._serve, args=(conn,),
                                          name=f"fams-client-{conn.id}", daemon=True)
                self._connections[conn.id] = conn
                self._threads[conn.id] = thread
            logger.info("Client %s da ket noi", conn.address)
            self._on_connection(ConnectionLog(conn.connected_at, conn.address, "", opened=True))
            self._on_change()
            thread.start()

    # ---------------- Phuc vu mot client ----------------

    def _serve(self, conn: Connection) -> None:
        reason = "client ngat ket noi"
        try:
            conn.sock.settimeout(IO_TIMEOUT_SECONDS)
            conn.sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            conn.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            while self._wait_readable(conn.sock):
                packet = read_packet(conn.sock)
                if packet is None:
                    break
                self._handle(conn, packet)
            else:
                reason = "server dung"
        except PacketError as exc:
            reason = f"goi tin sai dinh dang ({exc})"
        except (OSError, ConnectionError) as exc:
            reason = f"mat ket noi ({exc})"
        finally:
            conn.sock.close()
            with self._lock:
                self._connections.pop(conn.id, None)
                self._threads.pop(conn.id, None)
            logger.info("Dong ket noi %s: %s", conn.address, reason)
            self._on_connection(ConnectionLog(datetime.now(), conn.address, conn.login.email, False, reason))
            self._on_change()

    def _wait_readable(self, sock: socket.socket) -> bool:
        """Cho client gui goi tiep theo (khong gioi han thoi gian). False = server dang dung."""
        while not self._stopping.is_set():
            readable, _, _ = select.select([sock], [], [], _POLL_SECONDS)
            if readable:
                return True
        return False

    def _handle(self, conn: Connection, packet) -> None:
        started = time.perf_counter()
        before = (conn.login.email, conn.login.role)
        text, files = registry.execute(packet, ip=conn.ip, login=conn.login,
                                       session_factory=self._session_factory)
        try:
            data = encode(text, files)
        except PacketError as exc:
            text = {"ma": text["ma"], "lenh": text["lenh"], "trang_thai": "LOI",
                    "ma_loi": "payload_too_large", "thong_bao": str(exc)}
            data = encode(text)
        conn.sock.sendall(data)
        conn.packets += 1

        ok = text["trang_thai"] == "OK"
        log = PacketLog(
            at=datetime.now(), address=conn.address, email=conn.login.email or before[0],
            command=str(packet.text.get("lenh")), text_bytes=packet.text_bytes,
            file_bytes=packet.file_bytes, ok=ok,
            summary="OK" if ok else f"{text['ma_loi']}: {text['thong_bao']}",
            elapsed_ms=(time.perf_counter() - started) * 1000,
            request=_show(packet.text), response=_show(text))
        logger.info("%s %s %s chuoi=%sB tep=%sB -> %s (%.0f ms)", log.address, log.email or "-",
                    log.command, log.text_bytes, log.file_bytes, log.summary, log.elapsed_ms)
        self._on_packet(log)
        self._on_change()


def _show(value) -> str:
    text = json.dumps(_mask(value), ensure_ascii=False, indent=2, default=str)
    return text if len(text) <= _MAX_SHOWN_CHARS else text[:_MAX_SHOWN_CHARS] + "\n… (đã rút gọn)"


def _mask(value):
    if isinstance(value, dict):
        return {k: "***" if k in _HIDDEN_KEYS and v else _mask(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_mask(v) for v in value]
    return value


def local_ipv4() -> list[str]:
    """Dia chi IPv4 cua may nay, dia chi dang dung de ra mang dung dau. Client o may khac nhap mot
    trong cac dia chi nay; cung may thi dung 127.0.0.1."""
    found = []
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # connect() tren UDP chi chon card mang, KHONG gui goi tin nao ra ngoai.
        probe.connect(("10.255.255.255", 1))
        found.append(probe.getsockname()[0])
    except OSError:
        pass
    finally:
        probe.close()
    try:
        found += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        pass
    return list(dict.fromkeys(ip for ip in found if not ip.startswith("127.")))
