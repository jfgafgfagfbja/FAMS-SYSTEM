from datetime import date, datetime, time

from pgvector.sqlalchemy import Vector
from sqlalchemy import (Date, DateTime, Float, ForeignKey, Index, String, Text, Time,
                        UniqueConstraint, func)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base

# MOD-01 (Xac thuc va tai khoan): model + hang so vai tro nam o app/modules/m01_auth/models.py.
# Import lai o day de code cu (`models.User`, `models.ROLE_ADMIN`...) va Alembic van thay du 22 bang.
from app.modules.m01_auth.models import (  # noqa: E402,F401
    ROLE_ADMIN, ROLE_LECTURER, ROLE_STUDENT, ROLE_PARENT, ROLE_TRAINING, ROLE_AFFAIRS, ROLE_FACULTY, ROLE_FACULTY_LEADER, ROLE_BOARD, STAFF_ROLES, FACULTY_ROLES, PasswordReset, RefreshToken, RevokedToken, User)
from app.modules.m02_catalog.models import (  # noqa: E402,F401
    ROLE_BY_UNIT_TYPE,
    UNIT_AFFAIRS,
    UNIT_BOARD,
    UNIT_FACULTY,
    UNIT_TRAINING,
    Location,
    Room,
    Staff,
    Unit,
)
from app.modules.m07_notifications.models import Notification  # noqa: E402,F401
from app.modules.m09_audit.models import AuditLog, AttendanceAudit  # noqa: E402,F401


class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    student_code: Mapped[str] = mapped_column(String(20), unique=True)
    major: Mapped[str] = mapped_column(String(100), default="")
    cohort: Mapped[int] = mapped_column(default=0)
    faculty_id: Mapped[int | None] = mapped_column(ForeignKey("units.id"), nullable=True)
    consent_given: Mapped[bool] = mapped_column(default=False)
    consent_given_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # Dong y voi noi dung phien ban nao (core/consent.py), bang cach nao (self = SV tu bam,
    # paper = SV ky giay, can bo nhap thay) va ai ghi nhan. Luu email dang chu thay vi khoa
    # ngoai: bang nay da co mot khoa ngoai toi users (user_id), them khoa thu hai lam
    # quan he "user" khong con xac dinh duoc; ban chup email cung doc duoc khi tai khoan
    # can bo da bi xoa.
    consent_version: Mapped[str | None] = mapped_column(String(20), nullable=True)
    consent_method: Mapped[str | None] = mapped_column(String(10), nullable=True)
    consent_recorded_by: Mapped[str | None] = mapped_column(String(255), nullable=True)

    user: Mapped[User] = relationship(back_populates="student")
    faculty: Mapped[Unit | None] = relationship()
    embeddings: Mapped[list["FaceEmbedding"]] = relationship(back_populates="student")
    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="student")


class Lecturer(Base):
    __tablename__ = "lecturers"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    lecturer_code: Mapped[str] = mapped_column(String(20), unique=True)
    department: Mapped[str] = mapped_column(String(100), default="")
    faculty_id: Mapped[int | None] = mapped_column(ForeignKey("units.id"), nullable=True)

    user: Mapped[User] = relationship(back_populates="lecturer")
    faculty: Mapped[Unit | None] = relationship()


class Class(Base):
    __tablename__ = "classes"
    id: Mapped[int] = mapped_column(primary_key=True)
    class_code: Mapped[str] = mapped_column(String(30), unique=True)
    subject_name: Mapped[str] = mapped_column(String(255))
    lecturer_id: Mapped[int] = mapped_column(ForeignKey("lecturers.id"))
    semester: Mapped[str] = mapped_column(String(20))  # vd: 2026.1
    # Khoa quan ly hoc phan - quyet dinh pham vi xem cua can bo Khoa.
    faculty_id: Mapped[int | None] = mapped_column(ForeignKey("units.id"), nullable=True)

    lecturer: Mapped[Lecturer] = relationship()
    faculty: Mapped[Unit | None] = relationship()
    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="clazz")
    schedules: Mapped[list["Schedule"]] = relationship(back_populates="clazz")


class Enrollment(Base):
    __tablename__ = "enrollments"
    __table_args__ = (UniqueConstraint("student_id", "class_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))

    student: Mapped[Student] = relationship(back_populates="enrollments")
    clazz: Mapped[Class] = relationship(back_populates="enrollments")


class Schedule(Base):
    __tablename__ = "schedules"
    id: Mapped[int] = mapped_column(primary_key=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    weekday: Mapped[int] = mapped_column()  # 0 = thu 2
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)
    # Ten phong TU NHAP - chi co gia tri khi KHONG chon phong trong danh muc (room_id rong).
    # Khi da chon phong, ten/ma phong lay qua room_id (khong luu lai o day: room_id -> ma phong
    # la phu thuoc bac cau, luu ca hai vi pham 3NF va de lech nhau khi doi ma phong).
    room: Mapped[str | None] = mapped_column(String(50), nullable=True)
    room_id: Mapped[int | None] = mapped_column(ForeignKey("rooms.id"), nullable=True, index=True)
    location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id"), nullable=True)

    clazz: Mapped[Class] = relationship(back_populates="schedules")
    classroom: Mapped[Room | None] = relationship()
    location: Mapped[Location | None] = relationship()


class AttendanceSession(Base):
    __tablename__ = "attendance_sessions"
    # Moi lich hoc chi co toi da 1 phien diem danh trong 1 ngay - chan mo trung
    # o tang DB (open_session cung kiem tra truoc de tra 400 de hieu).
    __table_args__ = (UniqueConstraint("schedule_id", "session_date"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id"))
    session_date: Mapped[date] = mapped_column(Date)
    opened_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="open")  # open | closed

    schedule: Mapped[Schedule] = relationship()
    records: Mapped[list["AttendanceRecord"]] = relationship(back_populates="session")


class AttendanceRecord(Base):
    __tablename__ = "attendance_records"
    __table_args__ = (UniqueConstraint("session_id", "student_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("attendance_sessions.id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    checked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    status: Mapped[str] = mapped_column(String(10))  # present | late | absent | manual | excused
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    evidence_image: Mapped[str] = mapped_column(String(500), default="")
    # Nguon tao record: camera (GV quet ca lop), selfie (SV tu chup + GPS trinh
    # duyet), manual (GV xac nhan tay). latitude/longitude/location_accuracy chi
    # co gia tri khi source="selfie".
    source: Mapped[str] = mapped_column(String(10), default="camera")
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Khoang cach (m) tu vi tri SV toi dia diem diem danh khi tu diem danh (None neu khong doi chieu).
    distance_m: Mapped[float | None] = mapped_column(Float, nullable=True)

    session: Mapped[AttendanceSession] = relationship(back_populates="records")
    student: Mapped[Student] = relationship()


class FaceEmbedding(Base):
    __tablename__ = "face_embeddings"
    # Chi muc HNSW cho tim lang gieng gan nhat theo cosine (migration 3425299cc20d). Khai bao o
    # day de models khop voi DB: thieu khai bao thi `alembic revision --autogenerate` se de
    # xuat XOA chi muc nay (nhan dien cham han) va DB test tao bang create_all se thieu no.
    __table_args__ = (
        Index("ix_face_embeddings_embedding_hnsw", "embedding", postgresql_using="hnsw",
              postgresql_ops={"embedding": "vector_cosine_ops"}),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    embedding: Mapped[list[float]] = mapped_column(Vector(512))
    # Anh khuon mat (da cat) luu TAM de can bo doi chieu khi duyet - xoa ngay khi
    # duyet/tu choi (xem api/faces.py), dung voi dieu khoan dong y cua SV.
    source_image: Mapped[str] = mapped_column(String(500), default="")
    status: Mapped[str] = mapped_column(String(10), default="pending")  # pending | approved | rejected
    reject_reason: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    # Quy trinh duyet: chi P.CTSV duyet / tu choi (kem ly do khong hop le) -> he thong gui ket
    # qua cho SV -> SV xac nhan da nhan ket qua (student_ack_at).
    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    student_ack_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    student: Mapped[Student] = relationship(back_populates="embeddings")
    reviewer: Mapped[User | None] = relationship()


class LeaveRequest(Base):
    """Don xin phep vang cua sinh vien cho mot buoi hoc (lich hoc + ngay).

    Giang vien day lop hoac Lanh dao Khoa duyet / tu choi (bat buoc ly do khong hop le). He thong
    gui ket qua cho SV; SV xac nhan da nhan (student_ack_at). Don duoc duyet => buoi do ghi
    "vang co phep" (excused) thay vi "vang" khi dong phien, hoac doi ngay neu da ghi vang.
    """
    __tablename__ = "leave_requests"
    __table_args__ = (UniqueConstraint("student_id", "schedule_id", "absence_date"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), index=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id"), index=True)
    absence_date: Mapped[date] = mapped_column(Date)
    reason: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(10), default="pending")  # pending | approved | rejected
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # Ly do khong hop le khi tu choi (bat buoc), ghi chu tuy chon khi duyet.
    review_note: Mapped[str] = mapped_column(String(500), default="")
    student_ack_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    student: Mapped[Student] = relationship()
    schedule: Mapped[Schedule] = relationship()
    reviewer: Mapped[User | None] = relationship()


class Parent(Base):
    """Tai khoan phu huynh - admin/P.CTSV tao va lien ket thu cong voi (cac) con la SV
    (khong tu dang ky/tu moi qua email, theo dung quy trinh quan ly nguoi dung hien co)."""
    __tablename__ = "parents"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    phone: Mapped[str] = mapped_column(String(20), default="")
    # Tuy chon nhan thong bao diem danh cua con (phu huynh tu doi trong trang Tai khoan).
    # Di muon/vang luon co thong bao trong app; notify_present tat rieng tin "co mat" vi
    # day la loai nhieu nhat (moi buoi mot tin) va it can chu y nhat.
    notify_email: Mapped[bool] = mapped_column(default=True)
    notify_present: Mapped[bool] = mapped_column(default=True)

    user: Mapped[User] = relationship()
    children: Mapped[list["ParentStudent"]] = relationship(
        back_populates="parent", cascade="all, delete-orphan")


class ParentStudent(Base):
    """Lien ket phu huynh <-> sinh vien. 1 phu huynh co the theo doi nhieu con,
    1 SV co the duoc nhieu phu huynh theo doi (vd ca cha lan me)."""
    __tablename__ = "parent_students"
    __table_args__ = (UniqueConstraint("parent_id", "student_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    parent_id: Mapped[int] = mapped_column(ForeignKey("parents.id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))

    parent: Mapped[Parent] = relationship(back_populates="children")
    student: Mapped[Student] = relationship()
