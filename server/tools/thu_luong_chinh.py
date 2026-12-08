"""Client dong lenh: chay luong chinh qua socket TCP voi mo hinh nhan dien THAT, in tung goi tin.

    python tools/thu_luong_chinh.py --anh lop_hoc.jpg [--server 192.168.1.10:9999]

Can: server dang chay (python socket_main.py) va da chay tools/chuan_bi_demo.py.
"""
import argparse
import itertools
import os
import socket
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.transport import ReceivedFile  # noqa: E402
from app.socket_server.packet import encode, read_packet  # noqa: E402


class Client:
    def __init__(self, address: str):
        host, _, port = address.partition(":")
        self.sock = socket.create_connection((host, int(port or 9999)), timeout=120)
        self.ids = itertools.count(1)
        print("Da ket noi: client %s:%s -> server %s:%s" % (*self.sock.getsockname(), *self.sock.getpeername()))

    def send(self, command: str, data: dict | None = None, files: tuple = ()):
        raw = encode({"ma": next(self.ids), "lenh": command, "du_lieu": data}, list(files))
        self.sock.sendall(raw)
        reply = read_packet(self.sock)
        ok = reply.text["trang_thai"] == "OK"
        print(f"  -> {command:<22}{len(raw):>8} byte    <- {reply.text['trang_thai']}"
              f" {'' if ok else reply.text['ma_loi'] + ': ' + reply.text['thong_bao']}")
        if not ok:
            sys.exit(1)
        return reply.text["du_lieu"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Chay luong chinh qua socket TCP")
    parser.add_argument("--server", default="127.0.0.1:9999")
    parser.add_argument("--anh", required=True, help="anh chup lop hoc")
    parser.add_argument("--email", default="gv01@fams.edu.vn")
    parser.add_argument("--mat-khau", default="gv123")
    args = parser.parse_args()
    with open(args.anh, "rb") as f:
        photo = ReceivedFile(os.path.basename(args.anh), f.read())

    client = Client(args.server)
    print("1. Dang nhap")
    client.send("DANG_NHAP", {"email": args.email, "password": args.mat_khau})
    print("2. Mo phien diem danh")
    lessons = [s for s in client.send("LICH_DAY_HOM_NAY") if s["session_id"] is None]
    if not lessons:
        sys.exit("Hom nay khong co lich nao mo phien duoc - hay chay tools/chuan_bi_demo.py")
    lesson = lessons[-1]
    session = client.send("MO_PHIEN", {"schedule_id": lesson["schedule_id"], "session_date": str(date.today())})
    key = {"session_id": session["id"]}
    print(f"     Phien {session['id']} - lop {lesson['class_code']}")
    print("3. Gui tep anh, server nhan dien va tra ket qua")
    for _ in range(2):
        for face in client.send("NHAN_DIEN", key, (photo,)):
            print(f"     {face['status']:<16}{face['full_name'] or '(khong ro)':<24}do khop {face['confidence']}")
    print("4. Dong phien")
    summary = client.send("DONG_PHIEN", key)
    print(f"     Co mat {summary['present']}, vang {summary['absent']}, co phep {summary['excused']}")
    client.send("DANG_XUAT", {})


if __name__ == "__main__":
    main()
