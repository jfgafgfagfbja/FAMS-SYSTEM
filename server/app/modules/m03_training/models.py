"""MOD-03 - Models for lecturers, classes, enrollments, and schedules."""
from datetime import time

from sqlalchemy import ForeignKey, String, Time, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Lecturer(Base):
    __tablename__ = "lecturers"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    lecturer_code: Mapped[str] = mapped_column(String(20), unique=True)
    department: Mapped[str] = mapped_column(String(100), default="")
    faculty_id: Mapped[int | None] = mapped_column(ForeignKey("units.id"), nullable=True)

    user: Mapped["User"] = relationship(back_populates="lecturer")
    faculty: Mapped["Unit | None"] = relationship()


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
    faculty: Mapped["Unit | None"] = relationship()
    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="clazz")
    schedules: Mapped[list["Schedule"]] = relationship(back_populates="clazz")


class Enrollment(Base):
    __tablename__ = "enrollments"
    __table_args__ = (UniqueConstraint("student_id", "class_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))

    student: Mapped["Student"] = relationship(back_populates="enrollments")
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
    classroom: Mapped["Room | None"] = relationship()
    location: Mapped["Location | None"] = relationship()