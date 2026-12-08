"""Goi tin trao doi giua client va server qua socket TCP.

TCP la dong byte lien tuc, khong co ranh gioi goi tin: mot lan recv() co the nhan nua goi hoac
nhieu goi dinh nhau. Vi vay moi goi tin mo dau bang 12 byte ghi ro do dai de ben nhan doc du:

    +---------+------------------+------------------+----------------+-----------------+
    | "FAMS"  | do dai chuoi (N) | do dai tep (M)   | chuoi JSON     | noi dung cac tep|
    | 4 byte  | 4 byte, so nguyen| 4 byte, so nguyen| N byte, UTF-8  | M byte, nhi phan|
    +---------+------------------+------------------+----------------+-----------------+

So nguyen khong dau, byte cao truoc (network byte order). Nhieu tep nam noi tiep nhau; ten va kich
thuoc tung tep ghi trong chuoi, truong "tep": [{"ten": "frame.jpg", "kich_thuoc": 48213}].

Client gui:   {"ma": 7, "lenh": "MO_PHIEN", "du_lieu": {...}}
Server tra:   {"ma": 7, "lenh": "MO_PHIEN", "trang_thai": "OK",  "du_lieu": {...}}
              {"ma": 7, "lenh": "MO_PHIEN", "trang_thai": "LOI", "ma_loi": "...", "thong_bao": "..."}

"ma" do client tu danh so de ghep dung cau tra loi voi yeu cau.
"""
import json
import socket
import struct
from dataclasses import dataclass, field

from app.core.transport import ReceivedFile

MAGIC = b"FAMS"
HEADER = struct.Struct("!4sII")          # "FAMS", do dai chuoi, do dai tep
MAX_TEXT_BYTES = 8 * 1024 * 1024
MAX_FILE_BYTES = 32 * 1024 * 1024
_CHUNK = 64 * 1024


class PacketError(Exception):
    """Goi tin sai dinh dang - khong the doc tiep dong byte nay, phai dong ket noi."""


@dataclass
class Packet:
    text: dict
    files: list[ReceivedFile] = field(default_factory=list)
    text_bytes: int = 0
    file_bytes: int = 0


def encode(text: dict, files: list[ReceivedFile] | None = None) -> bytes:
    files = files or []
    if files:
        text = {**text, "tep": [{"ten": f.filename, "kich_thuoc": len(f.content)} for f in files]}
    body = json.dumps(text, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    blob = b"".join(f.content for f in files)
    if len(body) > MAX_TEXT_BYTES or len(blob) > MAX_FILE_BYTES:
        raise PacketError("Goi tin vuot qua kich thuoc cho phep")
    return HEADER.pack(MAGIC, len(body), len(blob)) + body + blob


def _recv_exact(sock: socket.socket, size: int) -> bytes:
    """Doc DUNG size byte: goi recv() lap lai vi moi lan co the chi nhan duoc mot phan."""
    buffer = bytearray()
    while len(buffer) < size:
        chunk = sock.recv(min(_CHUNK, size - len(buffer)))
        if not chunk:
            raise ConnectionError("Ket noi bi dong giua chung")
        buffer += chunk
    return bytes(buffer)


def read_packet(sock: socket.socket) -> Packet | None:
    """Doc tron mot goi tin. None = ben kia dong ket noi dung luc het goi (ngat binh thuong)."""
    first = sock.recv(HEADER.size)
    if not first:
        return None
    if not MAGIC.startswith(first[:4]):
        raise PacketError("Khong phai goi tin FAMS")
    if len(first) < HEADER.size:
        first += _recv_exact(sock, HEADER.size - len(first))
    magic, text_len, file_len = HEADER.unpack(first)
    if magic != MAGIC:
        raise PacketError("Khong phai goi tin FAMS")
    if text_len > MAX_TEXT_BYTES or file_len > MAX_FILE_BYTES:
        raise PacketError("Goi tin vuot qua kich thuoc cho phep")

    try:
        text = json.loads(_recv_exact(sock, text_len).decode("utf-8"))
    except ValueError as exc:            # sai UTF-8 hoac sai JSON
        raise PacketError("Phan chuoi cua goi tin khong phai JSON") from exc
    if not isinstance(text, dict):
        raise PacketError("Phan chuoi cua goi tin phai la mot doi tuong JSON")
    blob = _recv_exact(sock, file_len) if file_len else b""
    return Packet(text, _split_files(text.get("tep"), blob), text_len, file_len)


def _split_files(described, blob: bytes) -> list[ReceivedFile]:
    """Cat phan tep theo kich thuoc ghi trong chuoi; tong kich thuoc phai khop tung byte."""
    files, offset = [], 0
    try:
        for item in described or []:
            size = item["kich_thuoc"]
            if not isinstance(size, int) or size < 0:
                raise PacketError("Kich thuoc tep khong hop le")
            files.append(ReceivedFile(str(item["ten"]), blob[offset:offset + size]))
            offset += size
    except (KeyError, TypeError) as exc:
        raise PacketError("Danh sach tep khong hop le") from exc
    if offset != len(blob):
        raise PacketError("Kich thuoc tep khong khop voi noi dung nhan duoc")
    return files
