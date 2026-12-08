"""Client TCP toi gian cho test, va lop chuyen tiep de cac test nghiep vu viet truoc day
(goi theo dang client.get("/units")) chay qua SOCKET THAT, khong con di qua HTTP.

    FamsClient     gui lenh truc tiep: client.ok("DANH_SACH_DON_VI")
    LegacyClient   doi "dong tu + duong dan" cu thanh lenh socket theo bang ROUTES
"""
import itertools
import json
import re
import socket
from urllib.parse import parse_qsl, urlsplit

from app.core.exceptions import CODE_BY_STATUS
from app.core.media import MEDIA_PREFIX
from app.core.transport import ReceivedFile
from app.socket_server.packet import encode, read_packet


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


# "dong tu duong-dan" cu -> lenh socket. Phan {ten} tren duong dan thanh truong cung ten trong du_lieu.
ROUTES = [(method, re.compile("^" + re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", path) + "$"), name)
          for method, path, name in (line.split() for line in """
POST /auth/login DANG_NHAP
POST /auth/refresh LAM_MOI_PHIEN
POST /auth/logout DANG_XUAT
POST /auth/forgot-password QUEN_MAT_KHAU
POST /auth/reset-password DAT_LAI_MAT_KHAU
POST /auth/change-password DOI_MAT_KHAU
GET /auth/me THONG_TIN_TAI_KHOAN
GET /units DANH_SACH_DON_VI
POST /units THEM_DON_VI
PATCH /units/{unit_id} SUA_DON_VI
DELETE /units/{unit_id} XOA_DON_VI
GET /staff DANH_SACH_CAN_BO
POST /staff THEM_CAN_BO
PATCH /staff/{staff_id} SUA_CAN_BO
DELETE /staff/{staff_id} XOA_CAN_BO
GET /locations DANH_SACH_DIA_DIEM
POST /locations THEM_DIA_DIEM
PATCH /locations/{location_id} SUA_DIA_DIEM
DELETE /locations/{location_id} XOA_DIA_DIEM
GET /rooms DANH_SACH_PHONG
GET /rooms/buildings DANH_SACH_TOA_NHA
POST /rooms THEM_PHONG
PATCH /rooms/{room_id} SUA_PHONG
DELETE /rooms/{room_id} XOA_PHONG
GET /lecturers DANH_SACH_GIANG_VIEN
GET /lecturers/me/today-schedules LICH_DAY_HOM_NAY
POST /lecturers THEM_GIANG_VIEN
PATCH /lecturers/{lecturer_id} SUA_GIANG_VIEN
DELETE /lecturers/{lecturer_id} XOA_GIANG_VIEN
GET /classes DANH_SACH_LOP
POST /classes THEM_LOP
POST /classes/schedules THEM_LICH
PATCH /classes/schedules/{schedule_id} SUA_LICH
DELETE /classes/schedules/{schedule_id} XOA_LICH
GET /classes/{class_id} XEM_LOP
PATCH /classes/{class_id} SUA_LOP
DELETE /classes/{class_id} XOA_LOP
GET /classes/{class_id}/students SINH_VIEN_CUA_LOP
GET /classes/{class_id}/schedules LICH_CUA_LOP
POST /classes/{class_id}/enroll/{student_id} GHI_DANH
DELETE /classes/{class_id}/enroll/{student_id} HUY_GHI_DANH
GET /schedules DANH_SACH_LICH
GET /schedules/week LICH_TUAN
GET /students DANH_SACH_SINH_VIEN
POST /students THEM_SINH_VIEN
GET /students/consent-policy NOI_DUNG_DONG_Y
GET /students/me HO_SO_SINH_VIEN_CUA_TOI
GET /students/me/attendance CHUYEN_CAN_CUA_TOI
GET /students/{student_id} XEM_SINH_VIEN
PATCH /students/{student_id} SUA_SINH_VIEN
DELETE /students/{student_id} XOA_SINH_VIEN
GET /students/{student_id}/attendance CHUYEN_CAN_SINH_VIEN
POST /students/{student_id}/consent DONG_Y_SINH_TRAC
POST /students/{student_id}/consent/withdraw RUT_DONG_Y
GET /parents DANH_SACH_PHU_HUYNH
POST /parents THEM_PHU_HUYNH
GET /parents/me/preferences TUY_CHON_THONG_BAO
PATCH /parents/me/preferences SUA_TUY_CHON_THONG_BAO
GET /parents/me/children CON_CUA_TOI
GET /parents/me/children/{student_id}/attendance CHUYEN_CAN_CUA_CON
PATCH /parents/{parent_id} SUA_PHU_HUYNH
DELETE /parents/{parent_id} XOA_PHU_HUYNH
GET /parents/{parent_id}/children DANH_SACH_CON
POST /parents/{parent_id}/children LIEN_KET_CON
DELETE /parents/{parent_id}/children/{student_id} BO_LIEN_KET_CON
POST /faces/enroll/{student_id} DANG_KY_KHUON_MAT
GET /faces/mine KHUON_MAT_CUA_TOI
DELETE /faces/mine XOA_KHUON_MAT_CUA_TOI
POST /faces/mine/{embedding_id}/acknowledge XAC_NHAN_KET_QUA_KHUON_MAT
GET /faces/pending KHUON_MAT_CHO_DUYET
PATCH /faces/{embedding_id}/approve DUYET_KHUON_MAT
PATCH /faces/{embedding_id}/reject TU_CHOI_KHUON_MAT
POST /sessions MO_PHIEN
GET /sessions DANH_SACH_PHIEN
GET /sessions/{session_id} XEM_PHIEN
GET /sessions/{session_id}/checkin-info THONG_TIN_TU_DIEM_DANH
GET /sessions/{session_id}/roster DANH_SACH_LOP_PHIEN
PATCH /sessions/{session_id}/close DONG_PHIEN
POST /sessions/{session_id}/recognize NHAN_DIEN
POST /sessions/{session_id}/manual XAC_NHAN_TAY
POST /sessions/{session_id}/self-checkin TU_DIEM_DANH
GET /sessions/{session_id}/records KET_QUA_PHIEN
PATCH /sessions/{session_id}/records/{record_id} SUA_KET_QUA
GET /sessions/{session_id}/records/{record_id}/audits LICH_SU_SUA_KET_QUA
GET /leave-requests DANH_SACH_DON_XIN_PHEP
POST /leave-requests NOP_DON_XIN_PHEP
PATCH /leave-requests/{leave_id}/approve DUYET_DON
PATCH /leave-requests/{leave_id}/reject TU_CHOI_DON
POST /leave-requests/{leave_id}/acknowledge XAC_NHAN_KET_QUA_DON
GET /reports/attendance/warnings CANH_BAO_VANG
GET /reports/attendance/export XUAT_EXCEL
GET /reports/attendance/{class_id} BAO_CAO_LOP
GET /reports/overview TONG_QUAN
GET /reports/my-attendance BAO_CAO_CUA_TOI
GET /notifications DANH_SACH_THONG_BAO
GET /notifications/unread-count SO_THONG_BAO_CHUA_DOC
POST /notifications/read-all DOC_TAT_CA_THONG_BAO
POST /notifications/{notification_id}/read DOC_THONG_BAO
GET /audit-logs NHAT_KY_HE_THONG
""".strip().splitlines())]

STATUS_BY_CODE = {code: status for status, code in CODE_BY_STATUS.items()}


class LegacyReply:
    """Goi tin tra loi, doc duoc theo cach cac test cu doc."""

    def __init__(self, text, files):
        self._text, self.files = text, files
        ok = text["trang_thai"] == "OK"
        self.status_code = 200 if ok else STATUS_BY_CODE[text["ma_loi"]]
        self.headers = {}
        if "tong_so" in text:
            self.headers = {"X-Total-Count": str(text["tong_so"]), "x-total-count": str(text["tong_so"])}
        self.content = files[0].content if files else b""

    def json(self):
        if self.status_code == 200:
            return self._text["du_lieu"]
        return {"detail": self._text["thong_bao"], "code": self._text["ma_loi"]}

    @property
    def text(self):
        return json.dumps(self._text, ensure_ascii=False)


class LegacyClient:
    def __init__(self, port, db_session):
        self._port, self._db = port, db_session

    def get(self, path, **kwargs):
        return self._call("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self._call("POST", path, **kwargs)

    def patch(self, path, **kwargs):
        return self._call("PATCH", path, **kwargs)

    def delete(self, path, **kwargs):
        return self._call("DELETE", path, **kwargs)

    def _call(self, method, path, *, headers=None, params=None, json=None, data=None, files=None):
        command, body = self._translate(method, path)
        body |= {**(params or {}), **(data or {}), **(json or {})}
        if command == "DANG_NHAP":
            body["email"] = body.pop("username")
        self._db.flush()
        # Moi lan goi mot ket noi moi, dang nhap lai bang token - giong client vua noi lai sau khi rot mang.
        client = FamsClient(self._port)
        try:
            token = (headers or {}).get("Authorization", "").removeprefix("Bearer ")
            reply = None
            if token:
                reply = client.send("KHOI_PHUC_PHIEN", {"access_token": token})
            if reply is None or reply[0]["trang_thai"] == "OK":
                reply = client.send(command, body, _files(files))
            return LegacyReply(*reply)
        finally:
            client.close()
            self._db.expire_all()      # server ghi bang phien CSDL rieng, test phai doc lai

    @staticmethod
    def _translate(method, path):
        parts = urlsplit(path)
        if parts.path.startswith(MEDIA_PREFIX):
            return "TAI_ANH", {"path": path}
        for route_method, pattern, command in ROUTES:
            match = route_method == method and pattern.match(parts.path)
            if match:
                return command, {**match.groupdict(), **dict(parse_qsl(parts.query))}
        raise AssertionError(f"Chua co lenh socket cho {method} {path}")


def _files(files):
    """{"frame": (ten, noi dung, kieu)} hoac [("images", (ten, noi dung, kieu)), ...] -> [(ten, byte)]"""
    items = files.items() if isinstance(files, dict) else files or []
    return [(value[0], value[1] if isinstance(value[1], bytes) else value[1].read()) for _, value in items]
