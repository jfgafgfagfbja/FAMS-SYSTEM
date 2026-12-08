"""MOD-03 Dao tao - lenh socket: giang vien, lop hoc phan, ghi danh, lich hoc."""
from datetime import date

from pydantic import BaseModel

from app import schemas
from app.core.authz import (ACADEMIC_MANAGERS, CLASS_EDITORS, CLASS_VIEWERS,
                            ENROLL_SCHEDULE_EDITORS)
from app.db.models import FACULTY_ROLES, ROLE_ADMIN, ROLE_AFFAIRS, ROLE_LECTURER, ROLE_TRAINING
from app.modules.m03_training import class_service, lecturer_service, schedule_service
from app.socket_server.registry import Context, PageFilter, Reply, command, only

LECTURER_LIST_VIEWERS = (ROLE_ADMIN, ROLE_TRAINING, *FACULTY_ROLES)
SCHEDULE_LIST_VIEWERS = (ROLE_ADMIN, ROLE_TRAINING, ROLE_AFFAIRS, *FACULTY_ROLES)


# ---------------- Giang vien ----------------

class LecturerFilter(PageFilter):
    faculty_id: int | None = None


class LecturerId(BaseModel):
    lecturer_id: int


class LecturerUpdateData(schemas.LecturerUpdate, LecturerId):
    pass


@command("LICH_DAY_HOM_NAY", roles=(ROLE_LECTURER,), returns=list[schemas.TodayScheduleOut])
def today_schedules(ctx: Context):
    """Lich day hom nay cua giang vien dang dang nhap, kem phien da mo (neu co)."""
    lecturer = lecturer_service.get_own_profile(ctx.db, ctx.user)
    return schedule_service.today_schedules(ctx.db, lecturer)


@command("DANH_SACH_GIANG_VIEN", roles=LECTURER_LIST_VIEWERS, data=LecturerFilter,
         returns=list[schemas.LecturerOut])
def list_lecturers(ctx: Context, data: LecturerFilter):
    """Tim theo ma GV / ho ten. Can bo Khoa chi thay giang vien thuoc Khoa minh."""
    page = lecturer_service.list_lecturers(ctx.db, ctx.user, q=data.q, faculty_id=data.faculty_id,
                                           limit=data.limit, offset=data.offset)
    return Reply(page.items, total=page.total)


@command("THEM_GIANG_VIEN", roles=ACADEMIC_MANAGERS, data=schemas.LecturerCreate,
         returns=schemas.LecturerOut)
def create_lecturer(ctx: Context, data: schemas.LecturerCreate):
    return lecturer_service.create_lecturer(ctx.db, data)


@command("SUA_GIANG_VIEN", roles=ACADEMIC_MANAGERS, data=LecturerUpdateData,
         returns=schemas.LecturerOut)
def update_lecturer(ctx: Context, data: LecturerUpdateData):
    return lecturer_service.update_lecturer(ctx.db, data.lecturer_id,
                                            only(schemas.LecturerUpdate, data))


@command("XOA_GIANG_VIEN", roles=ACADEMIC_MANAGERS, data=LecturerId)
def delete_lecturer(ctx: Context, data: LecturerId):
    return lecturer_service.delete_lecturer(ctx.db, data.lecturer_id)


# ---------------- Lop hoc phan, ghi danh ----------------

class ClassFilter(PageFilter):
    semester: str | None = None
    faculty_id: int | None = None


class ClassId(BaseModel):
    class_id: int


class ClassUpdateData(schemas.ClassUpdate, ClassId):
    pass


class EnrollData(ClassId):
    student_id: int


@command("DANH_SACH_LOP", roles=CLASS_VIEWERS, data=ClassFilter, returns=list[schemas.ClassOut])
def list_classes(ctx: Context, data: ClassFilter):
    """Lop trong pham vi xem: quan tri / P.DT / P.CTSV toan truong, Khoa chi lop cua Khoa,
    giang vien chi lop minh day. Tim theo ma lop / ten mon."""
    page = class_service.list_classes(ctx.db, ctx.user, q=data.q, semester=data.semester,
                                      faculty_id=data.faculty_id, limit=data.limit,
                                      offset=data.offset)
    return Reply(page.items, total=page.total)


@command("XEM_LOP", data=ClassId, returns=schemas.ClassOut)
def get_class(ctx: Context, data: ClassId):
    return class_service.get_class(ctx.db, ctx.user, data.class_id)


@command("THEM_LOP", roles=CLASS_EDITORS, data=schemas.ClassCreate, returns=schemas.ClassOut)
def create_class(ctx: Context, data: schemas.ClassCreate):
    return class_service.create_class(ctx.db, ctx.user, data)


@command("SUA_LOP", roles=CLASS_EDITORS, data=ClassUpdateData, returns=schemas.ClassOut)
def update_class(ctx: Context, data: ClassUpdateData):
    return class_service.update_class(ctx.db, ctx.user, data.class_id, only(schemas.ClassUpdate, data))


@command("XOA_LOP", roles=CLASS_EDITORS, data=ClassId)
def delete_class(ctx: Context, data: ClassId):
    return class_service.delete_class(ctx.db, ctx.user, data.class_id)


@command("SINH_VIEN_CUA_LOP", data=ClassId, returns=list[schemas.StudentOut])
def list_class_students(ctx: Context, data: ClassId):
    return class_service.list_class_students(ctx.db, ctx.user, data.class_id)


@command("GHI_DANH", roles=ENROLL_SCHEDULE_EDITORS, data=EnrollData)
def enroll_student(ctx: Context, data: EnrollData):
    """Ghi danh va xep lich: chi quan tri vien / P.Dao tao."""
    return class_service.enroll_student(ctx.db, ctx.user, data.class_id, data.student_id)


@command("HUY_GHI_DANH", roles=ENROLL_SCHEDULE_EDITORS, data=EnrollData)
def unenroll_student(ctx: Context, data: EnrollData):
    return class_service.unenroll_student(ctx.db, ctx.user, data.class_id, data.student_id)


# ---------------- Lich hoc ----------------

class ScheduleId(BaseModel):
    schedule_id: int


class ScheduleUpdateData(schemas.ScheduleUpdate, ScheduleId):
    pass


class WeekData(BaseModel):
    start: date | None = None          # mot ngay bat ky trong tuan can xem, bo trong = tuan nay


@command("LICH_CUA_LOP", data=ClassId, returns=list[schemas.ScheduleOut])
def list_class_schedules(ctx: Context, data: ClassId):
    """Danh cho nguoi xem duoc lop, hoac sinh vien dang ghi danh lop do."""
    return schedule_service.list_class_schedules(ctx.db, ctx.user, data.class_id)


@command("THEM_LICH", roles=ENROLL_SCHEDULE_EDITORS, data=schemas.ScheduleCreate,
         returns=schemas.ScheduleOut)
def create_schedule(ctx: Context, data: schemas.ScheduleCreate):
    return schedule_service.create_schedule(ctx.db, ctx.user, data)


@command("SUA_LICH", roles=ENROLL_SCHEDULE_EDITORS, data=ScheduleUpdateData,
         returns=schemas.ScheduleOut)
def update_schedule(ctx: Context, data: ScheduleUpdateData):
    return schedule_service.update_schedule(ctx.db, ctx.user, data.schedule_id,
                                            only(schemas.ScheduleUpdate, data))


@command("XOA_LICH", roles=ENROLL_SCHEDULE_EDITORS, data=ScheduleId)
def delete_schedule(ctx: Context, data: ScheduleId):
    return schedule_service.delete_schedule(ctx.db, ctx.user, data.schedule_id)


@command("DANH_SACH_LICH", roles=SCHEDULE_LIST_VIEWERS, data=PageFilter,
         returns=list[schemas.ScheduleWithClassOut])
def list_all_schedules(ctx: Context, data: PageFilter):
    """Lich hoc kem thong tin lop; tim theo ma lop / ten mon / phong."""
    page = schedule_service.list_all_schedules(ctx.db, ctx.user, q=data.q, limit=data.limit,
                                               offset=data.offset)
    return Reply(page.items, total=page.total)


@command("LICH_TUAN", data=WeekData, returns=list[schemas.WeekSlotOut])
def week_schedule(ctx: Context, data: WeekData):
    """Lich hoc / lich day tu thu 2 den chu nhat cua tuan chua ngay start."""
    return schedule_service.week_schedule(ctx.db, ctx.user, data.start)
