"""MOD-04 - Model nguoi hoc: sinh vien, phu huynh va lien ket phu huynh-con."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.modules.m01_auth.models import User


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
    consent_version: Mapped[str | None] = mapped_column(String(20), nullable=True)
    consent_method: Mapped[str | None] = mapped_column(String(10), nullable=True)
    consent_recorded_by: Mapped[str | None] = mapped_column(String(255), nullable=True)

    user: Mapped[User] = relationship(back_populates="student")
    faculty: Mapped["Unit | None"] = relationship()
    embeddings: Mapped[list["FaceEmbedding"]] = relationship(back_populates="student")
    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="student")


class Parent(Base):
    __tablename__ = "parents"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    phone: Mapped[str] = mapped_column(String(20), default="")
    notify_email: Mapped[bool] = mapped_column(default=True)
    notify_present: Mapped[bool] = mapped_column(default=True)

    user: Mapped[User] = relationship()
    children: Mapped[list["ParentStudent"]] = relationship(
        back_populates="parent", cascade="all, delete-orphan")


class ParentStudent(Base):
    __tablename__ = "parent_students"
    __table_args__ = (UniqueConstraint("parent_id", "student_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    parent_id: Mapped[int] = mapped_column(ForeignKey("parents.id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))

    parent: Mapped[Parent] = relationship(back_populates="children")
    student: Mapped[Student] = relationship()
