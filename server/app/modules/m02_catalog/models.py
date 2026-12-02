"""MOD-02 models: organization, locations and rooms."""
from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.modules.m01_auth.models import (
    ROLE_AFFAIRS,
    ROLE_BOARD,
    ROLE_FACULTY,
    ROLE_TRAINING,
    User,
)

UNIT_FACULTY = "faculty"
UNIT_TRAINING = "training"
UNIT_AFFAIRS = "student_affairs"
UNIT_BOARD = "board"
ROLE_BY_UNIT_TYPE = {
    UNIT_FACULTY: ROLE_FACULTY,
    UNIT_TRAINING: ROLE_TRAINING,
    UNIT_AFFAIRS: ROLE_AFFAIRS,
    UNIT_BOARD: ROLE_BOARD,
}


class Unit(Base):
    """Don vi trong truong: Khoa, Phong Dao tao, Phong Cong tac SV, Ban nganh."""

    __tablename__ = "units"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(255))
    type: Mapped[str] = mapped_column(String(20))


class Staff(Base):
    """Ho so can bo phong ban; vai tro duoc suy ra tu loai don vi."""

    __tablename__ = "staff"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    unit_id: Mapped[int] = mapped_column(ForeignKey("units.id"))
    position: Mapped[str] = mapped_column(String(100), default="")

    user: Mapped[User] = relationship()
    unit: Mapped[Unit] = relationship()


class Location(Base):
    """Dia diem diem danh (co so/toa nha) va ban kinh cho phep khi check-in GPS."""

    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(255))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    radius_m: Mapped[float] = mapped_column(Float, default=150.0)
    is_default: Mapped[bool] = mapped_column(default=False)


class Room(Base):
    """Phong hoc, co the co toa do va ban kinh GPS rieng."""

    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(255))
    building: Mapped[str | None] = mapped_column(String(100), nullable=True)
    floor: Mapped[int | None] = mapped_column(nullable=True)
    capacity: Mapped[int | None] = mapped_column(nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    radius_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_id: Mapped[int] = mapped_column(ForeignKey("locations.id"), index=True)
    is_active: Mapped[bool] = mapped_column(default=True)

    location: Mapped[Location] = relationship()
