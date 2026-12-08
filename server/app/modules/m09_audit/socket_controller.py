"""MOD-09 Nhat ky he thong - lenh socket."""
from datetime import date

from pydantic import Field

from app import schemas
from app.db.models import ROLE_ADMIN, ROLE_FACULTY_LEADER
from app.modules.m09_audit.services import audit_log_service
from app.socket_server.registry import Context, PageFilter, Reply, command

AUDIT_VIEWERS = (ROLE_ADMIN, ROLE_FACULTY_LEADER)


class AuditFilter(PageFilter):
    """q tim theo email nguoi thao tac, doi tuong, hanh dong; action loc theo nhom, vd "auth."."""
    action: str | None = None
    success: bool | None = None
    date_from: date | None = None
    date_to: date | None = None
    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)


@command("NHAT_KY_HE_THONG", roles=AUDIT_VIEWERS, data=AuditFilter, returns=list[schemas.AuditLogOut])
def list_audit_logs(ctx: Context, data: AuditFilter):
    page = audit_log_service.list_audit_logs(
        ctx.db, ctx.user, q=data.q, action=data.action, success=data.success,
        date_from=data.date_from, date_to=data.date_to, limit=data.limit, offset=data.offset)
    return Reply(page.items, total=page.total)
