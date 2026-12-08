"""MOD-06 Diem danh - lenh socket.

  Luong chinh     mo phien -> gui anh -> nhan dien -> dong phien
  Sinh vien       tu diem danh bang anh tu chup + vi tri
  Sau buoi hoc    xem, sua ket qua (bat buoc ly do), lich su sua
  Don xin phep    sinh vien nop -> giang vien / Lanh dao Khoa duyet -> sinh vien xac nhan ket qua
"""
from pydantic import BaseModel, Field

from app import schemas
from app.core.authz import CLASS_VIEWERS, LEAVE_REVIEWERS, LEAVE_VIEWERS
from app.core.exceptions import BadRequestError
from app.db.models import ROLE_ADMIN, ROLE_LECTURER, ROLE_STUDENT
from app.modules.m05_faces.services import face_service
from app.modules.m06_attendance.services import attendance_service, leave_service, session_service
from app.modules.m06_attendance.services.attendance_service import EXCUSE_EDITORS
from app.socket_server.registry import Context, command, only

OPERATORS = (ROLE_LECTURER, ROLE_ADMIN)      # GV lop minh / quan tri vien
STUDENT_ONLY = (ROLE_STUDENT,)


# ---------------- Luong chinh ----------------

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
    with face_service.engine_lock:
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
    with face_service.engine_lock:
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


# ---------------- Sinh vien tu diem danh ----------------

class SelfCheckinData(SessionId):
    latitude: float | None = None
    longitude: float | None = None
    accuracy: float | None = None
    is_mocked: bool = False


@command("THONG_TIN_TU_DIEM_DANH", roles=STUDENT_ONLY, data=SessionId, returns=schemas.CheckinInfoOut)
def checkin_info(ctx: Context, data: SessionId):
    """Sinh vien xem phong hoc cua buoi truoc khi tu diem danh."""
    return session_service.checkin_info(ctx.db, ctx.user, data.session_id)


@command("TU_DIEM_DANH", roles=STUDENT_ONLY, data=SelfCheckinData, returns=schemas.SelfCheckinResult)
async def self_checkin(ctx: Context, data: SelfCheckinData):
    """Nhan TEP ANH tu chup + toa do; chi so voi khuon mat cua chinh sinh vien dang dang nhap."""
    frame = ctx.one_file()
    with face_service.engine_lock:
        try:
            return await attendance_service.self_checkin(
                ctx.db, ctx.user, data.session_id, frame=frame, latitude=data.latitude,
                longitude=data.longitude, accuracy=data.accuracy, is_mocked=data.is_mocked)
        except ValueError as exc:          # tep gui len khong phai anh
            raise BadRequestError(str(exc)) from exc


# ---------------- Ket qua sau buoi hoc ----------------

class RecordId(SessionId):
    record_id: int


class RecordUpdateData(schemas.RecordUpdate, RecordId):
    pass


@command("KET_QUA_PHIEN", roles=CLASS_VIEWERS, data=SessionId, returns=list[schemas.RecordOut])
def list_records(ctx: Context, data: SessionId):
    return attendance_service.list_records(ctx.db, ctx.user, data.session_id)


@command("SUA_KET_QUA", roles=(*OPERATORS, *EXCUSE_EDITORS), data=RecordUpdateData,
         returns=schemas.RecordOut)
def update_record(ctx: Context, data: RecordUpdateData):
    """Bat buoc ly do, moi lan sua deu luu lich su. Phong ban chi duyet / huy "Co phep"."""
    return attendance_service.update_record(ctx.db, ctx.user, data.session_id, data.record_id,
                                            only(schemas.RecordUpdate, data))


@command("LICH_SU_SUA_KET_QUA", roles=CLASS_VIEWERS, data=RecordId,
         returns=list[schemas.AttendanceAuditOut])
def record_audits(ctx: Context, data: RecordId):
    return attendance_service.record_audits(ctx.db, ctx.user, data.session_id, data.record_id)


# ---------------- Don xin phep vang ----------------

class LeaveFilter(BaseModel):
    status: str | None = None
    class_id: int | None = None
    limit: int = Field(default=100, ge=1, le=500)


class LeaveId(BaseModel):
    leave_id: int


class LeaveApproveData(schemas.LeaveApprove, LeaveId):
    pass


class LeaveRejectData(schemas.LeaveReject, LeaveId):
    pass


@command("DANH_SACH_DON_XIN_PHEP", roles=LEAVE_VIEWERS, data=LeaveFilter,
         returns=list[schemas.LeaveRequestOut])
def list_leaves(ctx: Context, data: LeaveFilter):
    """Sinh vien: don cua minh; giang vien: lop minh day; Lanh dao Khoa: thuoc Khoa;
    quan tri vien, P.CTSV: toan truong."""
    return leave_service.list_requests(ctx.db, ctx.user, status=data.status, class_id=data.class_id,
                                       limit=data.limit)


@command("NOP_DON_XIN_PHEP", roles=STUDENT_ONLY, data=schemas.LeaveRequestCreate,
         returns=schemas.LeaveRequestOut)
def create_leave(ctx: Context, data: schemas.LeaveRequestCreate):
    """Xin vang mot buoi (lich hoc + ngay); giang vien cua lop nhan thong bao."""
    return leave_service.create(ctx.db, ctx.user, data)


@command("DUYET_DON", roles=LEAVE_REVIEWERS, data=LeaveApproveData, returns=schemas.LeaveRequestOut)
def approve_leave(ctx: Context, data: LeaveApproveData):
    """Duyet -> buoi do tinh vang co phep; ket qua duoc gui cho sinh vien."""
    return leave_service.approve(ctx.db, ctx.user, data.leave_id, only(schemas.LeaveApprove, data))


@command("TU_CHOI_DON", roles=LEAVE_REVIEWERS, data=LeaveRejectData, returns=schemas.LeaveRequestOut)
def reject_leave(ctx: Context, data: LeaveRejectData):
    """Bat buoc kem ly do khong hop le."""
    return leave_service.reject(ctx.db, ctx.user, data.leave_id, only(schemas.LeaveReject, data))


@command("XAC_NHAN_KET_QUA_DON", roles=STUDENT_ONLY, data=LeaveId, returns=schemas.LeaveRequestOut)
def acknowledge_leave(ctx: Context, data: LeaveId):
    return leave_service.acknowledge(ctx.db, ctx.user, data.leave_id)
