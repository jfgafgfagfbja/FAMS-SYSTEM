"""MOD-08 Bao cao - lenh socket: chuyen can theo lop, canh bao vang, tep Excel, thong ke tong hop."""
from pydantic import BaseModel

from app import schemas
from app.core.authz import OVERVIEW_VIEWERS
from app.core.transport import ReceivedFile
from app.modules.m08_reports import report_service
from app.socket_server.registry import Context, Reply, command


class ClassId(BaseModel):
    class_id: int


class ExportData(ClassId):
    semester: str


class OverviewFilter(BaseModel):
    semester: str | None = None


@command("BAO_CAO_LOP", data=ClassId, returns=list[dict])
def class_attendance(ctx: Context, data: ClassId):
    """Ti le vang cua tung sinh vien trong lop, kem co canh bao."""
    return report_service.class_attendance(ctx.db, ctx.user, data.class_id)


@command("CANH_BAO_VANG", data=ClassId, returns=list[dict])
def warnings(ctx: Context, data: ClassId):
    """Sinh vien vuot nguong vang (vang / tong buoi da hoc >= ABSENCE_WARN_RATIO)."""
    return report_service.attendance_warnings(ctx.db, ctx.user, data.class_id)


@command("XUAT_EXCEL", data=ExportData)
def export_excel(ctx: Context, data: ExportData):
    """Tra ve TEP Excel: trang 1 la bang sinh vien x buoi hoc, trang 2 thong ke lop."""
    excel = report_service.export_attendance(ctx.db, ctx.user, data.class_id, data.semester)
    return Reply(files=[ReceivedFile(excel.filename, excel.content.getvalue())])


@command("TONG_QUAN", roles=OVERVIEW_VIEWERS, data=OverviewFilter, returns=schemas.OverviewOut)
def overview(ctx: Context, data: OverviewFilter):
    """Thong ke theo hoc ky, chia theo Khoa (chi so lieu, khong ten / anh)."""
    return report_service.overview(ctx.db, ctx.user, data.semester)


@command("BAO_CAO_CUA_TOI", returns=list[dict])
def my_attendance(ctx: Context):
    """Sinh vien xem tom tat chuyen can theo tung lop (chi tinh phien da dong)."""
    return report_service.my_attendance_summary(ctx.db, ctx.user)
