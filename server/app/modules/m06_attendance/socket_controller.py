"""MOD-06 Diem danh - lenh socket cua luong chinh: mo phien -> gui anh -> nhan dien -> dong phien.

TV4 bo sung cac lenh con lai (tu diem danh, sua ket qua, lich su sua, don xin phep).
"""
import threading

from pydantic import BaseModel

from app import schemas
from app.core.authz import CLASS_VIEWERS
from app.core.exceptions import BadRequestError
from app.db.models import ROLE_ADMIN, ROLE_LECTURER
from app.services import attendance_service, face_service, session_service
from app.socket_server.registry import Context, command

OPERATORS = (ROLE_LECTURER, ROLE_ADMIN)      # GV lop minh / quan tri vien

# Moi client mot luong, nhung nhan dien chay lan luot: mo hinh da tu dung het cac nhan CPU, va bo dem
# so khung xac nhan cua phien khong bi hai luong cung cong mot luc.
_recognition_lock = threading.Lock()


class SessionId(BaseModel):
    session_id: int


class SessionFilter(BaseModel):
    status: str | None = None
    class_id: int | None = None
    limit: int | None = None


class ManualData(SessionId):
    student_id: int


def warm_up() -> None:
    """Nap san mo hinh nhan dien khi server khoi dong, de anh dau tien khong phai cho."""
    with _recognition_lock:
        face_service.get_engine()


@command("MO_PHIEN", roles=OPERATORS, data=schemas.SessionCreate, returns=schemas.SessionOut)
def open_session(ctx: Context, data: schemas.SessionCreate):
    return session_service.open_session(ctx.db, ctx.user, data)


@command("DANH_SACH_PHIEN", roles=CLASS_VIEWERS, data=SessionFilter,
         returns=list[schemas.SessionDetail])
def list_sessions(ctx: Context, data: SessionFilter):
    return session_service.list_sessions(ctx.db, ctx.user, status=data.status,
                                         class_id=data.class_id, limit=data.limit)


@command("XEM_PHIEN", roles=CLASS_VIEWERS, data=SessionId, returns=schemas.SessionDetail)
def get_session(ctx: Context, data: SessionId):
    return session_service.get_session(ctx.db, ctx.user, data.session_id)


@command("DANH_SACH_LOP_PHIEN", roles=CLASS_VIEWERS, data=SessionId,
         returns=list[schemas.RosterEntryOut])
def roster(ctx: Context, data: SessionId):
    """Danh sach sinh vien cua lop kem trang thai diem danh trong phien."""
    return attendance_service.roster(ctx.db, ctx.user, data.session_id)


@command("NHAN_DIEN", roles=OPERATORS, data=SessionId, returns=list[schemas.RecognizeResult])
async def recognize(ctx: Context, data: SessionId):
    """Nhan TEP ANH chup lop hoc -> tim khuon mat, so khop voi sinh vien cua lop -> ghi diem danh."""
    frame = ctx.one_file()
    with _recognition_lock:
        try:
            return await attendance_service.recognize(ctx.db, ctx.user, data.session_id, frame)
        except ValueError as exc:          # tep gui len khong phai anh
            raise BadRequestError(str(exc)) from exc


@command("XAC_NHAN_TAY", roles=OPERATORS, data=ManualData, returns=schemas.RecordOut)
def manual_check(ctx: Context, data: ManualData):
    return attendance_service.manual_check(ctx.db, ctx.user, data.session_id,
                                           schemas.ManualCheck(student_id=data.student_id))


@command("DONG_PHIEN", roles=OPERATORS, data=SessionId, returns=dict)
def close_session(ctx: Context, data: SessionId):
    """Sinh vien chua diem danh -> vang; tra ve tong hop co mat / vang / canh bao."""
    return session_service.close_session_by_user(ctx.db, ctx.user, data.session_id)
