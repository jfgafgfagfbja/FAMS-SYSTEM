"""MOD-01 Xac thuc va tai khoan - lenh socket.

Dang nhap gan voi KET NOI: sau DANG_NHAP, moi lenh tren cung socket do deu la cua nguoi vua dang
nhap. Mat ket noi roi noi lai thi client gui KHOI_PHUC_PHIEN kem token da luu, khong phai go lai
mat khau; token het han thi LAM_MOI_PHIEN.
"""
import os
from urllib.parse import parse_qs, urlsplit

from pydantic import BaseModel

from app import schemas
from app.core.config import settings
from app.core.exceptions import ForbiddenError
from app.core.media import MEDIA_PREFIX
from app.core.security import authenticate_token
from app.core.transport import ReceivedFile
from app.modules.m01_auth import media_service
from app.modules.m01_auth import service as auth_service
from app.socket_server.registry import Context, Reply, command


class LoginData(BaseModel):
    email: str
    password: str


class ResumeData(BaseModel):
    access_token: str


class MediaData(BaseModel):
    path: str


def _accept(ctx: Context, token: schemas.Token) -> schemas.Token:
    """Gan ket noi nay voi chu cua token vua cap."""
    user, _ = authenticate_token(ctx.db, token.access_token)
    ctx.login.accept(token.access_token, user)
    return token


@command("KIEM_TRA_KET_NOI", public=True)
def ping(ctx: Context):
    """Client goi ngay sau khi noi socket, va de do duong truyen con song."""
    return {"server": "FAMS", "phien_ban": settings.APP_VERSION, "ip_client": ctx.ip}


@command("DANG_NHAP", public=True, data=LoginData, returns=schemas.Token,
         rate=settings.LOGIN_RATE_LIMIT)
def login(ctx: Context, data: LoginData):
    return _accept(ctx, auth_service.login(ctx.db, ctx, data.email, data.password))


@command("KHOI_PHUC_PHIEN", public=True, data=ResumeData, rate="120/minute")
def resume(ctx: Context, data: ResumeData):
    """Noi lai sau khi rot mang: dung access token da luu thay cho mat khau."""
    user, _ = authenticate_token(ctx.db, data.access_token)
    ctx.login.accept(data.access_token, user)
    return {"ok": True}


@command("LAM_MOI_PHIEN", public=True, data=schemas.RefreshRequest, returns=schemas.Token,
         rate="60/minute")
def refresh(ctx: Context, data: schemas.RefreshRequest):
    """Doi refresh token lay cap token moi (token cu bi thu hoi)."""
    return _accept(ctx, auth_service.refresh(ctx.db, data.refresh_token))


@command("DANG_XUAT", data=schemas.LogoutRequest)
def logout(ctx: Context, data: schemas.LogoutRequest):
    result = auth_service.logout(ctx.db, ctx, ctx.user, data.refresh_token)
    ctx.login.clear()
    return result


@command("THONG_TIN_TAI_KHOAN", returns=schemas.MeOut)
def me(ctx: Context):
    return auth_service.me(ctx.db, ctx.user)


@command("DOI_MAT_KHAU", data=schemas.ChangePasswordRequest, returns=schemas.Token, rate="10/minute")
def change_password(ctx: Context, data: schemas.ChangePasswordRequest):
    """Moi phien khac bi dang xuat; ket noi nay nhan token moi va dung tiep."""
    return _accept(ctx, auth_service.change_password(ctx.db, ctx.user, data))


@command("QUEN_MAT_KHAU", public=True, data=schemas.ForgotPasswordRequest, rate="3/hour")
def forgot_password(ctx: Context, data: schemas.ForgotPasswordRequest):
    return auth_service.forgot_password(ctx.db, data.email)


@command("DAT_LAI_MAT_KHAU", public=True, data=schemas.ResetPasswordRequest, rate="10/hour")
def reset_password(ctx: Context, data: schemas.ResetPasswordRequest):
    return auth_service.reset_password(ctx.db, data)


@command("TAI_ANH", data=MediaData)
def media(ctx: Context, data: MediaData):
    """Gui ve tep anh bang chung. Duong dan co chu ky lay tu lenh truoc do (vd DANH_SACH_LOP_PHIEN),
    nen chi nguoi da duoc xem du lieu kem anh moi tai duoc anh."""
    parts = urlsplit(data.path)
    query = parse_qs(parts.query)
    exp = query.get("exp", ["0"])[0]
    if not parts.path.startswith(MEDIA_PREFIX) or not exp.isdigit():
        raise ForbiddenError("Lien ket anh khong hop le hoac da het han")
    full_path = media_service.resolve_signed(parts.path[len(MEDIA_PREFIX):], int(exp),
                                             query.get("sig", [""])[0])
    with open(full_path, "rb") as f:
        return Reply(files=[ReceivedFile(os.path.basename(full_path), f.read())])
