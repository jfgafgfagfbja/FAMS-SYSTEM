"""Chuan bi buoi demo luong chinh tren CSDL dang cau hinh (chay lai bao nhieu lan cung duoc).

  - Lop "DEMO.SOCKET" cua giang vien gv01, ghi danh sv01 va sv02.
  - Mot lich hoc bat dau ngay bay gio, de mo phien duoc lap tuc (du lieu mau chi co lich sang thu 2).
  - Khuon mat cua sv01 lay tu tep anh hoac webcam, duyet san.

Chi dung toi lop demo va khuon mat cua sv01, khong sua hay xoa du lieu khac.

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
from app.modules.m05_faces.services import face_service  # noqa: E402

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
    """Buoi hoc 2 gio bat dau tu bay gio. Buoi demo chua mo phien lan nao thi tinh gio lai, de quet
    trong 15 phut toi duoc ghi "co mat"; buoi da dung thi giu nguyen va them buoi moi."""
    now = datetime.now()
    schedule = (db.query(models.Schedule)
                .filter_by(class_id=clazz.id, weekday=now.weekday(), room="DEMO")
                .filter(~db.query(models.AttendanceSession)
                        .filter_by(schedule_id=models.Schedule.id).exists()).first())
    if schedule is None:
        schedule = models.Schedule(class_id=clazz.id, weekday=now.weekday(), room="DEMO")
        db.add(schedule)
    end = now + timedelta(hours=2)
    schedule.start_time = now.time().replace(second=0, microsecond=0)
    schedule.end_time = end.time().replace(second=0, microsecond=0) if end.date() == now.date() else time(23, 59)
    db.commit()
    return schedule


def enroll(db, image: bytes) -> tuple[bool, str]:
    """Them mot khuon mat cho sv01 va duyet luon (tai khoan mau, dung cho demo). (dat?, thong bao)"""
    student = _person(db, models.Student, "sv01@fams.edu.vn")
    try:
        ok, message = face_service.enroll_face(db, student.id, image)
    except ValueError as exc:          # tep khong phai anh
        return False, str(exc)
    if not ok:
        return False, message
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
    return True, f"Da dang ky khuon mat cho {student.student_code} {student.user.full_name}"


def _open_camera(cv2):
    """Webcam dau tien doc duoc hinh. DirectShow mo nhanh hon tren Windows; khong duoc thi thu cach khac."""
    for backend in ([cv2.CAP_DSHOW] if sys.platform == "win32" else []) + [cv2.CAP_ANY]:
        camera = cv2.VideoCapture(0, backend)
        if camera.isOpened():
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            if camera.read()[0]:
                return camera
        camera.release()
    return None


class CaptureWindow:
    """Xem truoc webcam va chup. Anh khong dat (mo, toi, mat nho...) thi hien ly do de chup lai.

    Ve bang Tkinter: OpenCV cua server la ban headless, khong co cua so hinh anh (cv2.imshow).
    """

    WIDTH = 800

    def __init__(self, db):
        import cv2
        import tkinter as tk
        self._cv2, self._tk, self._db = cv2, tk, db
        self.saved = 0
        self._frame = self._photo = None
        self._camera = _open_camera(cv2)
        if self._camera is None:
            sys.exit("Khong mo duoc webcam. Dong ung dung dang dung camera (Zoom, Teams, trinh duyet...) "
                     "hoac dung tep anh: chuan_bi_demo.bat --anh D:\\mat.jpg")
        self.root = root = tk.Tk()
        root.title("FAMS - Đăng ký khuôn mặt cho sinh viên SV0001")
        root.resizable(False, False)
        self._preview = tk.Label(root, bg="black")
        self._preview.pack()
        self.message = tk.StringVar(value="Nhìn thẳng vào camera, đủ sáng, chỉ một người. Nhấn PHÍM CÁCH để chụp.")
        self._label = tk.Label(root, textvariable=self.message, font=("Segoe UI", 13), wraplength=self.WIDTH - 40, pady=10)
        self._label.pack()
        buttons = tk.Frame(root, pady=8)
        buttons.pack()
        tk.Button(buttons, text="Chụp (phím cách)", font=("Segoe UI", 12), width=18, command=self.shoot).pack(side="left", padx=6)
        self._close = tk.Button(buttons, text="Bỏ qua", font=("Segoe UI", 12), width=12, command=root.destroy)
        self._close.pack(side="left", padx=6)
        root.bind("<space>", lambda _event: self.shoot())
        root.bind("<Escape>", lambda _event: root.destroy())
        root.attributes("-topmost", True)
        root.after(10, self._refresh)

    def run(self) -> int:
        """Mo cua so cho toi khi nguoi dung dong; tra ve so anh da dang ky."""
        try:
            self.root.mainloop()
        finally:
            self._camera.release()
        return self.saved

    def _refresh(self) -> None:
        ok, frame = self._camera.read()
        if ok:
            self._frame = frame
            height = round(frame.shape[0] * self.WIDTH / frame.shape[1])
            # Lat ngang nhu soi guong cho de canh mat; anh dang ky van la anh goc.
            shown = self._cv2.flip(self._cv2.resize(frame, (self.WIDTH, height)), 1)
            self._photo = self._tk.PhotoImage(data=self._cv2.imencode(".ppm", shown)[1].tobytes())
            self._preview.configure(image=self._photo)
        self.root.after(40, self._refresh)

    def shoot(self) -> str:
        if self._frame is None:
            return "break"
        image = self._cv2.imencode(".jpg", self._frame, [self._cv2.IMWRITE_JPEG_QUALITY, 95])[1].tobytes()
        self.message.set("Đang kiểm tra ảnh…")
        self.root.update_idletasks()
        ok, text = enroll(self._db, image)
        self.saved += ok
        self._label.configure(fg="#15803d" if ok else "#b91c1c")
        self.message.set(f"✔ {text} (ảnh thứ {self.saved}). Có thể chụp thêm 1–2 góc mặt, rồi bấm Xong." if ok
                         else f"Chưa được: {text}. Hãy chụp lại.")
        if ok:
            self._close.configure(text="Xong")
        return "break"                 # phim cach khong bam them nut dang duoc chon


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
                ok, message = enroll(db, f.read())
            print(message if ok else f"Anh khong dung duoc: {message}")
            if not ok:
                sys.exit(1)
        elif args.camera:
            print("Dang nap mo hinh nhan dien va mo webcam...")
            face_service.get_engine()
            saved = CaptureWindow(db).run()
            print(f"Da dang ky {saved} anh khuon mat cho SV0001." if saved
                  else "CHUA dang ky khuon mat nao - server se khong nhan ra ai. Hay chay lai.")
        count = (db.query(models.FaceEmbedding).join(models.Student)
                 .filter(models.FaceEmbedding.status == "approved", models.Student.consent_given.is_(True)).count())
        print(f"Khuon mat server nhan dien duoc luc nay: {count}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
