"""MOD-03 Dao tao - lenh socket. Moi co lenh can cho luong chinh; TV5 bo sung cac lenh con lai."""
from app import schemas
from app.db.models import ROLE_LECTURER
from app.services import lecturer_service, schedule_service
from app.socket_server.registry import Context, command


@command("LICH_DAY_HOM_NAY", roles=(ROLE_LECTURER,), returns=list[schemas.TodayScheduleOut])
def today_schedules(ctx: Context):
    """Lich day hom nay cua giang vien dang dang nhap, kem phien da mo (neu co)."""
    lecturer = lecturer_service.get_own_profile(ctx.db, ctx.user)
    return schedule_service.today_schedules(ctx.db, lecturer)
