"""MOD-04 Nguoi hoc - lenh socket: sinh vien, dong y sinh trac, phu huynh va lien ket con."""
from pydantic import BaseModel

from app import schemas
from app.core.authz import STUDENT_MANAGERS
from app.db.models import (FACULTY_ROLES, ROLE_ADMIN, ROLE_AFFAIRS, ROLE_LECTURER, ROLE_PARENT,
                           ROLE_TRAINING)
from app.modules.m04_learners.services import parent_service, student_service
from app.modules.m08_reports import report_service
from app.socket_server.registry import Context, PageFilter, Reply, command, only

STUDENT_LIST_VIEWERS = (ROLE_ADMIN, ROLE_TRAINING, ROLE_AFFAIRS, *FACULTY_ROLES, ROLE_LECTURER)
ATTENDANCE_DETAIL_VIEWERS = (ROLE_ADMIN, ROLE_TRAINING, ROLE_AFFAIRS, *FACULTY_ROLES)
# P.Dao tao duoc xem ho so phu huynh (khong sua) theo ma tran quyen.
PARENT_VIEWERS = (ROLE_ADMIN, ROLE_AFFAIRS, ROLE_TRAINING)
PARENT_ONLY = (ROLE_PARENT,)


# ---------------- Sinh vien ----------------

class StudentFilter(PageFilter):
    faculty_id: int | None = None


class StudentId(BaseModel):
    student_id: int


class StudentUpdateData(schemas.StudentUpdate, StudentId):
    pass


class SemesterFilter(BaseModel):
    semester: str | None = None


class StudentAttendanceData(StudentId, SemesterFilter):
    pass


@command("DANH_SACH_SINH_VIEN", roles=STUDENT_LIST_VIEWERS, data=StudentFilter,
         returns=list[schemas.StudentOut])
def list_students(ctx: Context, data: StudentFilter):
    """Sinh vien trong pham vi xem cua nguoi goi; tim theo MSSV / ho ten."""
    page = student_service.list_students(ctx.db, ctx.user, q=data.q, faculty_id=data.faculty_id,
                                         limit=data.limit, offset=data.offset)
    return Reply(page.items, total=page.total)


@command("XEM_SINH_VIEN", roles=STUDENT_LIST_VIEWERS, data=StudentId, returns=schemas.StudentOut)
def get_student(ctx: Context, data: StudentId):
    return student_service.get_student(ctx.db, ctx.user, data.student_id)


@command("HO_SO_SINH_VIEN_CUA_TOI", returns=schemas.StudentOut)
def my_record(ctx: Context):
    return student_service.get_my_record(ctx.db, ctx.user)


@command("THEM_SINH_VIEN", roles=STUDENT_MANAGERS, data=schemas.StudentCreate,
         returns=schemas.StudentOut)
def create_student(ctx: Context, data: schemas.StudentCreate):
    return student_service.create_student(ctx.db, data)


@command("SUA_SINH_VIEN", roles=STUDENT_MANAGERS, data=StudentUpdateData, returns=schemas.StudentOut)
def update_student(ctx: Context, data: StudentUpdateData):
    return student_service.update_student(ctx.db, data.student_id, only(schemas.StudentUpdate, data))


@command("XOA_SINH_VIEN", roles=STUDENT_MANAGERS, data=StudentId)
def delete_student(ctx: Context, data: StudentId):
    return student_service.delete_student(ctx.db, data.student_id)


@command("CHUYEN_CAN_CUA_TOI", data=SemesterFilter, returns=list[schemas.MyClassAttendanceOut])
def my_attendance(ctx: Context, data: SemesterFilter):
    return report_service.my_attendance_detail(ctx.db, ctx.user, data.semester)


@command("CHUYEN_CAN_SINH_VIEN", roles=ATTENDANCE_DETAIL_VIEWERS, data=StudentAttendanceData,
         returns=list[schemas.MyClassAttendanceOut])
def student_attendance(ctx: Context, data: StudentAttendanceData):
    """Phong ban / Khoa xem chuyen can chi tiet mot sinh vien (vd de duyet don xin phep)."""
    return report_service.student_attendance_for_viewer(ctx.db, ctx.user, data.student_id,
                                                        data.semester)


# ---------------- Dong y sinh trac ----------------

class ConsentData(schemas.ConsentRequest, StudentId):
    pass


@command("NOI_DUNG_DONG_Y", returns=schemas.ConsentPolicyOut)
def consent_policy(_ctx: Context):
    return student_service.consent_policy_text()


@command("DONG_Y_SINH_TRAC", data=ConsentData)
def give_consent(ctx: Context, data: ConsentData):
    """Sinh vien tu xac nhan (method=self) hoac can bo nhap ban giay (method=paper)."""
    return student_service.give_consent(ctx.db, ctx.user, data.student_id,
                                        only(schemas.ConsentRequest, data))


@command("RUT_DONG_Y", data=StudentId)
def withdraw_consent(ctx: Context, data: StudentId):
    """Rut dong y: xoa ngay toan bo anh va vector khuon mat."""
    return student_service.withdraw_student_consent(ctx.db, ctx.user, data.student_id)


# ---------------- Can bo quan ly phu huynh ----------------

class ParentId(BaseModel):
    parent_id: int


class ParentUpdateData(schemas.ParentUpdate, ParentId):
    pass


class LinkChildData(schemas.ParentLinkChild, ParentId):
    pass


class UnlinkChildData(ParentId, StudentId):
    pass


@command("DANH_SACH_PHU_HUYNH", roles=PARENT_VIEWERS, data=PageFilter, returns=list[schemas.ParentOut])
def list_parents(ctx: Context, data: PageFilter):
    page = parent_service.list_parents(ctx.db, q=data.q, limit=data.limit, offset=data.offset)
    return Reply(page.items, total=page.total)


@command("THEM_PHU_HUYNH", roles=STUDENT_MANAGERS, data=schemas.ParentCreate, returns=schemas.ParentOut)
def create_parent(ctx: Context, data: schemas.ParentCreate):
    return parent_service.create_parent(ctx.db, data)


@command("SUA_PHU_HUYNH", roles=STUDENT_MANAGERS, data=ParentUpdateData, returns=schemas.ParentOut)
def update_parent(ctx: Context, data: ParentUpdateData):
    return parent_service.update_parent(ctx.db, data.parent_id, only(schemas.ParentUpdate, data))


@command("XOA_PHU_HUYNH", roles=STUDENT_MANAGERS, data=ParentId)
def delete_parent(ctx: Context, data: ParentId):
    return parent_service.delete_parent(ctx.db, data.parent_id)


@command("DANH_SACH_CON", roles=PARENT_VIEWERS, data=ParentId, returns=list[schemas.StudentOut])
def list_children(ctx: Context, data: ParentId):
    return parent_service.list_children_of(ctx.db, data.parent_id)


@command("LIEN_KET_CON", roles=STUDENT_MANAGERS, data=LinkChildData)
def link_child(ctx: Context, data: LinkChildData):
    return parent_service.link_child(ctx.db, data.parent_id, only(schemas.ParentLinkChild, data))


@command("BO_LIEN_KET_CON", roles=STUDENT_MANAGERS, data=UnlinkChildData)
def unlink_child(ctx: Context, data: UnlinkChildData):
    return parent_service.unlink_child(ctx.db, data.parent_id, data.student_id)


# ---------------- Phu huynh tu dung ----------------

@command("TUY_CHON_THONG_BAO", roles=PARENT_ONLY, returns=schemas.ParentPreferencesOut)
def my_preferences(ctx: Context):
    return parent_service.my_preferences(ctx.db, ctx.user)


@command("SUA_TUY_CHON_THONG_BAO", roles=PARENT_ONLY, data=schemas.ParentPreferencesUpdate,
         returns=schemas.ParentPreferencesOut)
def update_my_preferences(ctx: Context, data: schemas.ParentPreferencesUpdate):
    return parent_service.update_my_preferences(ctx.db, ctx.user, data)


@command("CON_CUA_TOI", roles=PARENT_ONLY, returns=list[schemas.ParentChildOut])
def my_children(ctx: Context):
    return parent_service.my_children(ctx.db, ctx.user)


@command("CHUYEN_CAN_CUA_CON", roles=PARENT_ONLY, data=StudentAttendanceData,
         returns=list[schemas.MyClassAttendanceOut])
def child_attendance(ctx: Context, data: StudentAttendanceData):
    return parent_service.child_attendance(ctx.db, ctx.user, data.student_id, data.semester)
