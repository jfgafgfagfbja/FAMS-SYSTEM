"""MOD-05 Khuon mat - lenh socket: dang ky anh, P.CTSV duyet, sinh vien tu quan ly du lieu cua minh."""
from pydantic import BaseModel

from app import schemas
from app.core.authz import FACE_REVIEWERS
from app.core.exceptions import BadRequestError
from app.db.models import ROLE_STUDENT
from app.modules.m05_faces.services import face_data_service, face_service
from app.socket_server.registry import Context, command, only

STUDENT_ONLY = (ROLE_STUDENT,)


class EnrollData(BaseModel):
    student_id: int


class FaceId(BaseModel):
    embedding_id: int


class RejectData(schemas.FaceRejectBody, FaceId):
    pass


@command("DANG_KY_KHUON_MAT", data=EnrollData, returns=schemas.EnrollResult)
async def enroll(ctx: Context, data: EnrollData):
    """Nhan mot hoac nhieu TEP ANH khuon mat; moi anh dat thanh mot mau cho duyet.
    Duoc goi boi chinh sinh vien, quan tri vien / P.CTSV, hoac giang vien day sinh vien do."""
    if not ctx.files:
        raise BadRequestError("Lenh nay can gui kem it nhat mot anh")
    with face_service.engine_lock:
        return await face_data_service.enroll(ctx.db, ctx.user, data.student_id, ctx.files)


@command("KHUON_MAT_CUA_TOI", roles=STUDENT_ONLY, returns=list[schemas.FaceMineOut])
def my_faces(ctx: Context):
    return face_data_service.my_faces(ctx.db, ctx.user)


@command("XOA_KHUON_MAT_CUA_TOI", roles=STUDENT_ONLY)
def delete_my_faces(ctx: Context):
    """Xoa toan bo du lieu khuon mat cua minh va rut lai dong y."""
    return face_data_service.delete_my_faces(ctx.db, ctx.user)


@command("XAC_NHAN_KET_QUA_KHUON_MAT", roles=STUDENT_ONLY, data=FaceId, returns=schemas.FaceMineOut)
def acknowledge(ctx: Context, data: FaceId):
    """Sinh vien xac nhan da nhan ket qua duyet (duyet / tu choi kem ly do)."""
    return face_data_service.acknowledge(ctx.db, ctx.user, data.embedding_id)


@command("KHUON_MAT_CHO_DUYET", roles=FACE_REVIEWERS, returns=list[schemas.FacePendingOut])
def list_pending(ctx: Context):
    return face_data_service.list_pending(ctx.db)


@command("DUYET_KHUON_MAT", roles=FACE_REVIEWERS, data=FaceId)
def approve(ctx: Context, data: FaceId):
    return face_data_service.approve(ctx.db, ctx.user, data.embedding_id)


@command("TU_CHOI_KHUON_MAT", roles=FACE_REVIEWERS, data=RejectData)
def reject(ctx: Context, data: RejectData):
    """Bat buoc kem ly do khong hop le; ket qua duoc gui cho sinh vien."""
    return face_data_service.reject(ctx.db, ctx.user, data.embedding_id,
                                    only(schemas.FaceRejectBody, data))
