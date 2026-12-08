"""Chuan bi buoi demo luong chinh tren CSDL dang cau hinh (chay lai bao nhieu lan cung duoc).

  - Lop "DEMO.SOCKET" cua giang vien gv01, ghi danh sv01 va sv02.
  - Mot lich hoc bat dau ngay bay gio, de mo phien duoc lap tuc (du lieu mau chi co lich sang thu 2).
  - Khuon mat cua sv01 lay tu tep anh hoac webcam, duyet san.

Chi THEM du lieu (lop demo, khuon mat cua sv01), khong sua hay xoa du lieu khac.

    python tools/chuan_bi_demo.py                       chi tao lop va lich hoc
    python tools/chuan_bi_demo.py --anh mat_toi.jpg     kem khuon mat tu tep anh
    python tools/chuan_bi_demo.py --camera              chup khuon mat bang webcam
"""
import argparse
import os
import sys
from datetime import datetime, time, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.consent import CONSENT_VERSION  # noqa: E402
from app.core.media import delete_media  # noqa: E402
from app.db import models  # noqa: E402
from app.db.database import SessionLocal  # noqa: E402
from app.services import face_service  # noqa: E402

CLASS_CODE = "DEMO.SOCKET"


def _person(db, model, email):
    person = db.query(model).join(models.User, model.user_id == models.User.id).filter(
        models.User.email == email).first()
    if person is None:
        sys.exit(f"Chua co tai khoan {email}. Hay chay: python seed.py")
    return person


def ensure_class(db) -> models.Class:
    lecturer = _person(db, models.Lecturer, "gv01@fams.edu.vn")
    clazz = db.query(models.Class).filter_by(class_code=CLASS_CODE).first()
    if clazz is None:
        clazz = models.Class(class_code=CLASS_CODE, subject_name="Demo client - server",
                             lecturer_id=lecturer.id, semester="2026.1", faculty_id=lecturer.faculty_id)
        db.add(clazz)
        db.flush()
    for email in ("sv01@fams.edu.vn", "sv02@fams.edu.vn"):
        student = _person(db, models.Student, email)
        if not db.query(models.Enrollment).filter_by(class_id=clazz.id, student_id=student.id).first():
            db.add(models.Enrollment(class_id=clazz.id, student_id=student.id))
    db.commit()
    return clazz


def ensure_schedule(db, clazz: models.Class) -> models.Schedule:
    """Lich hom nay con mo phien duoc: dang trong gio va chua co phien nao trong ngay."""
    now = datetime.now()
    for schedule in db.query(models.Schedule).filter_by(class_id=clazz.id, weekday=now.weekday()):
        used = db.query(models.AttendanceSession).filter_by(
            schedule_id=schedule.id, session_date=now.date()).first()
        if used is None and schedule.start_time <= now.time() < schedule.end_time:
            return schedule
    end = now + timedelta(hours=2)
    schedule = models.Schedule(
        class_id=clazz.id, weekday=now.weekday(), start_time=now.time().replace(second=0, microsecond=0),
        end_time=end.time().replace(second=0, microsecond=0) if end.date() == now.date() else time(23, 59),
        room="DEMO")
    db.add(schedule)
    db.commit()
    return schedule


def capture_from_camera() -> bytes:
    import cv2
    camera = cv2.VideoCapture(0)
    try:
        if not camera.isOpened():
            sys.exit("Khong mo duoc webcam")
        print("Nhin vao camera - nhan PHIM CACH de chup, ESC de huy")
        while True:
            ok, frame = camera.read()
            if not ok:
                sys.exit("Khong doc duoc hinh tu webcam")
            cv2.imshow("Chup khuon mat - PHIM CACH de chup", frame)
            key = cv2.waitKey(30)
            if key == 27:
                sys.exit("Da huy")
            if key == 32:
                return cv2.imencode(".jpg", frame)[1].tobytes()
    finally:
        camera.release()
        cv2.destroyAllWindows()


def enroll(db, image: bytes) -> None:
    """Them mot khuon mat cho sv01 va duyet luon (tai khoan mau, dung cho demo)."""
    student = _person(db, models.Student, "sv01@fams.edu.vn")
    ok, message = face_service.enroll_face(db, student.id, image)
    if not ok:
        sys.exit(f"Anh khong dung duoc: {message}")
    if not student.consent_given:
        student.consent_given, student.consent_given_at = True, datetime.now()
        student.consent_version, student.consent_method = CONSENT_VERSION, "paper"
        student.consent_recorded_by = "tools/chuan_bi_demo.py"
    face = (db.query(models.FaceEmbedding).filter_by(student_id=student.id, status="pending")
            .order_by(models.FaceEmbedding.id.desc()).first())
    face.status, face.reviewed_at = "approved", datetime.now()
    delete_media(face.source_image)
    face.source_image = ""
    db.commit()
    print(f"Khuon mat da gan cho {student.student_code} {student.user.full_name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Chuan bi du lieu demo luong chinh")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--anh", help="tep anh chan dung, chi co mot khuon mat")
    source.add_argument("--camera", action="store_true", help="chup bang webcam")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        schedule = ensure_schedule(db, ensure_class(db))
        print(f"Lop {CLASS_CODE}: mo phien duoc tu bay gio den {schedule.end_time:%H:%M} "
              "(dang nhap gv01@fams.edu.vn)")
        if args.anh:
            with open(args.anh, "rb") as f:
                enroll(db, f.read())
        elif args.camera:
            enroll(db, capture_from_camera())
    finally:
        db.close()


if __name__ == "__main__":
    main()
