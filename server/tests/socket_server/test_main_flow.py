"""Luong chinh: dang nhap -> mo phien -> gui tep anh -> server nhan dien, tra ket qua -> dong phien.

Phan nhan dien khuon mat duoc thay bang ham gia (khong can mo hinh); tools/thu_luong_chinh.py chay
cung luong nay voi mo hinh that.
"""
from datetime import date

import pytest

from app.core.config import settings
from app.db import models
from app.modules.m05_faces.services import face_service


@pytest.fixture()
def evidence_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "EVIDENCE_DIR", str(tmp_path))
    return tmp_path


def _recognizes(student_id, received):
    def fake(db, data, class_id):
        received.append(data)
        return [{"student_id": student_id, "confidence": 0.91, "bbox": [1, 2, 30, 40],
                 "is_spoof": False, "liveness_score": 0.97}]
    return fake


def test_main_flow(seed, connect, db_session, monkeypatch, evidence_dir):
    monkeypatch.setattr(settings, "CONFIRM_FRAMES", 2)
    received = []
    monkeypatch.setattr(face_service, "recognize_frame", _recognizes(seed["sv1_id"], received))
    gv = connect()

    gv.login("gv1@test.local", "gv123")
    [lesson] = gv.ok("LICH_DAY_HOM_NAY")
    assert lesson["schedule_id"] == seed["schedule1_id"] and lesson["session_id"] is None

    session = gv.ok("MO_PHIEN", {"schedule_id": lesson["schedule_id"], "session_date": str(date.today())})
    assert session["status"] == "open"
    assert [s["id"] for s in gv.ok("DANH_SACH_PHIEN", {"status": "open"})] == [session["id"]]
    key = {"session_id": session["id"]}

    image = bytes(range(256)) * 400                              # ~100 KB, di qua nhieu lan recv()
    [first] = gv.ok("NHAN_DIEN", key, [("frame.jpg", image)])
    assert (first["status"], first["confirm_count"], first["confirm_needed"]) == ("confirming", 1, 2)
    [second] = gv.ok("NHAN_DIEN", key, [("frame.jpg", image)])
    assert (second["status"], second["full_name"]) == ("recognized", "SV Mot")
    assert received == [image, image]

    [entry] = gv.ok("DANH_SACH_LOP_PHIEN", key)
    assert entry["status"] == "present"
    _, [photo] = gv.send("TAI_ANH", {"path": entry["evidence_image"]})
    assert photo.content == image

    summary = gv.ok("DONG_PHIEN", key)
    assert (summary["present"], summary["absent"]) == (1, 0)
    assert gv.ok("XEM_PHIEN", key)["status"] == "closed"
    assert gv.error("NHAN_DIEN", key, [("frame.jpg", image)]) == "not_found"
    db_session.expire_all()
    assert db_session.query(models.AttendanceRecord).one().source == "camera"


def test_students_not_recognized_are_marked_absent_on_close(seed, connect):
    gv = connect()
    gv.login("gv1@test.local", "gv123")
    session = gv.ok("MO_PHIEN", {"schedule_id": seed["schedule1_id"], "session_date": str(date.today())})
    assert gv.ok("DONG_PHIEN", {"session_id": session["id"]})["absent"] == 1


def test_manual_confirmation(seed, connect):
    gv = connect()
    gv.login("gv1@test.local", "gv123")
    session = gv.ok("MO_PHIEN", {"schedule_id": seed["schedule1_id"], "session_date": str(date.today())})
    body = {"session_id": session["id"], "student_id": seed["sv1_id"]}
    assert gv.ok("XAC_NHAN_TAY", body)["status"] == "manual"
    assert gv.error("XAC_NHAN_TAY", body) == "bad_request"


def test_recognition_needs_one_readable_image(seed, connect):
    gv = connect()
    gv.login("gv1@test.local", "gv123")
    session = gv.ok("MO_PHIEN", {"schedule_id": seed["schedule1_id"], "session_date": str(date.today())})
    key = {"session_id": session["id"]}
    assert gv.error("NHAN_DIEN", key) == "bad_request"
    assert gv.error("NHAN_DIEN", key, [("a.jpg", b"khong phai anh")]) == "bad_request"


def test_lecturer_cannot_touch_another_lecturers_session(seed, connect):
    owner, other = connect(), connect()
    owner.login("gv1@test.local", "gv123")
    other.login("gv2@test.local", "gv123")
    session = owner.ok("MO_PHIEN", {"schedule_id": seed["schedule1_id"], "session_date": str(date.today())})
    key = {"session_id": session["id"]}
    for command in ("XEM_PHIEN", "DANH_SACH_LOP_PHIEN", "DONG_PHIEN"):
        assert other.error(command, key) == "forbidden"


def test_evidence_photo_needs_a_valid_signature(seed, connect, evidence_dir):
    (evidence_dir / "1").mkdir()
    (evidence_dir / "1" / "a.jpg").write_bytes(b"x")
    gv = connect()
    gv.login("gv1@test.local", "gv123")
    for path in ("/evidence/1/a.jpg", "/evidence/1/a.jpg?exp=9999999999&sig=sai", "/../.env?exp=1&sig=x", ""):
        assert gv.error("TAI_ANH", {"path": path}) == "forbidden"
