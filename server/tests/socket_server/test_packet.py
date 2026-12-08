"""Dinh dang goi tin: TCP co the cat nho hoac dinh lien cac goi, ben nhan van phai doc dung."""
import socket
import threading

import pytest

from app.core.transport import ReceivedFile
from app.socket_server.packet import HEADER, MAGIC, MAX_FILE_BYTES, PacketError, encode, read_packet


@pytest.fixture()
def pair():
    a, b = socket.socketpair()
    a.settimeout(5)
    b.settimeout(5)
    yield a, b
    a.close()
    b.close()


def test_text_and_files_survive_the_round_trip(pair):
    a, b = pair
    a.sendall(encode({"lenh": "X", "du_lieu": {"ten": "Nguyễn Văn Ánh"}},
                     [ReceivedFile("a.jpg", b"\x00\xff" * 10), ReceivedFile("rong.txt", b"")]))
    packet = read_packet(b)
    assert packet.text["du_lieu"] == {"ten": "Nguyễn Văn Ánh"}
    assert [(f.filename, f.content) for f in packet.files] == [("a.jpg", b"\x00\xff" * 10), ("rong.txt", b"")]


def test_packet_split_into_single_bytes_is_reassembled(pair):
    a, b = pair
    data = encode({"lenh": "X"}, [ReceivedFile("a", b"12345")])
    thread = threading.Thread(target=lambda: [a.sendall(data[i:i + 1]) for i in range(len(data))])
    thread.start()
    packet = read_packet(b)
    thread.join()
    assert packet.text["lenh"] == "X" and packet.files[0].content == b"12345"


def test_packets_glued_together_are_separated(pair):
    a, b = pair
    a.sendall(encode({"ma": 1}) + encode({"ma": 2}, [ReceivedFile("f", b"zz")]) + encode({"ma": 3}))
    assert [read_packet(b).text["ma"] for _ in range(3)] == [1, 2, 3]


def test_clean_disconnect_between_packets_returns_none(pair):
    a, b = pair
    a.close()
    assert read_packet(b) is None


def test_disconnect_in_the_middle_of_a_packet_is_an_error(pair):
    a, b = pair
    a.sendall(encode({"lenh": "X"})[:-3])
    a.close()
    with pytest.raises(ConnectionError):
        read_packet(b)


_WRONG_SIZE = b'{"tep":[{"ten":"a","kich_thuoc":9}]}'


@pytest.mark.parametrize("data", [
    b"GET / HTTP/1.1\r\nHost: x\r\n\r\n",                                 # trinh duyet goi nham vao
    HEADER.pack(MAGIC, 5, 0) + b"xxxxx",                                   # khong phai JSON
    HEADER.pack(MAGIC, 2, 0) + b"[]",                                      # JSON nhung khong phai doi tuong
    HEADER.pack(MAGIC, 10, MAX_FILE_BYTES + 1),                            # khai bao tep qua lon
    HEADER.pack(MAGIC, 2, 3) + b"{}" + b"abc",                             # co tep nhung khong khai bao
    HEADER.pack(MAGIC, len(_WRONG_SIZE), 1) + _WRONG_SIZE + b"a",          # khai 9 byte, gui 1 byte
])
def test_malformed_packets_are_rejected(pair, data):
    a, b = pair
    a.sendall(data)
    with pytest.raises(PacketError):
        read_packet(b)
