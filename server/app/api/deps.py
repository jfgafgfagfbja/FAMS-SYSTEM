"""Phu thuoc dung chung cho cac controller HTTP (ban cu).

    def handler(db: DbSession, user: CurrentUser): ...
    def handler(db: DbSession, user: models.User = Depends(require_roles(ROLE_ADMIN))): ...

Moi request dung MOT phien DB (get_db): service va repository nhan phien nay qua tham so,
khong tu mo phien rieng - nho vay MOD-09 audit hook gan dung nguoi thao tac
va moi thay doi nam trong cung giao dich cua request.
"""
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ForbiddenError
from app.core.security import authenticate_token
from app.db import models
from app.db.database import get_db
from app.modules.m09_audit.services.audit import set_actor

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_PREFIX}/auth/login")


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    user, payload = authenticate_token(db, token)
    request.state.token_payload = payload
    # Moi thay doi trong request duoc ghi nhat ky voi dung actor (modules/m09_audit/services/audit.py).
    set_actor(db, user, request)
    return user


def require_roles(*roles: str):
    def checker(user: models.User = Depends(get_current_user)) -> models.User:
        if user.role not in roles:
            raise ForbiddenError("Khong du quyen")
        return user

    return checker


DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[models.User, Depends(get_current_user)]

__all__ = ["DbSession", "CurrentUser", "get_db", "get_current_user", "require_roles"]
