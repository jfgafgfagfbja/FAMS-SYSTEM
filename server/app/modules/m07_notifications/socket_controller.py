"""MOD-07 Thong bao - lenh socket cua hop thu (moi tai khoan chi thay thong bao cua minh)."""
from pydantic import BaseModel, Field

from app import schemas
from app.modules.m07_notifications.services import notification_service
from app.socket_server.registry import Context, command


class NotificationFilter(BaseModel):
    unread_only: bool = False
    limit: int = Field(default=50, ge=1, le=200)


class NotificationId(BaseModel):
    notification_id: int


@command("DANH_SACH_THONG_BAO", data=NotificationFilter, returns=list[schemas.NotificationOut])
def list_notifications(ctx: Context, data: NotificationFilter):
    return notification_service.list_notifications(ctx.db, ctx.user, unread_only=data.unread_only,
                                                   limit=data.limit)


@command("SO_THONG_BAO_CHUA_DOC", returns=schemas.UnreadCountOut)
def unread_count(ctx: Context):
    return notification_service.unread_count(ctx.db, ctx.user)


@command("DOC_THONG_BAO", data=NotificationId, returns=schemas.NotificationOut)
def mark_read(ctx: Context, data: NotificationId):
    return notification_service.mark_read(ctx.db, ctx.user, data.notification_id)


@command("DOC_TAT_CA_THONG_BAO")
def mark_all_read(ctx: Context):
    return notification_service.mark_all_read(ctx.db, ctx.user)
