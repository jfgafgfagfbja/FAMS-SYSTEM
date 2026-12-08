"""Bang lenh cua server: moi lenh client gui len ung voi dung mot ham xu ly.

Trong mo-dun cua minh, tao socket_controller.py (chu C cua MVC) va khai bao:

    from app.socket_server.registry import Context, command

    @command("MO_PHIEN", roles=(ROLE_LECTURER, ROLE_ADMIN),
             data=schemas.SessionCreate, returns=schemas.SessionOut)
    def open_session(ctx: Context, data: schemas.SessionCreate):
        return session_service.open_session(ctx.db, ctx.user, data)

roles    vai tro duoc goi (bo trong = moi tai khoan da dang nhap; public=True = chua can dang nhap)
data     kieu du lieu cua "du_lieu" client gui - sai kieu/thieu truong thi tra loi ngay
returns  kieu du lieu tra ve - chi cac truong khai bao trong schema moi duoc gui ra ngoai
rate     gioi han tan suat theo IP, vd "30/minute"

Tra ve Reply(...) khi can gui kem tep hoac tong so ban ghi. Loi nghiep vu: nem AppError nhu cu.
Lenh sua gom khoa + du lieu: ke thua schema, them khoa, roi lay lai schema goc bang only(...).
"""
import asyncio
import inspect
import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any

from limits import parse
from limits.storage import MemoryStorage
from limits.strategies import MovingWindowRateLimiter
from pydantic import BaseModel, TypeAdapter, ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (AppError, BadRequestError, ForbiddenError, TooManyRequestsError,
                                 UnauthorizedError)
from app.core.security import authenticate_token
from app.core.transport import ReceivedFile
from app.db import models
from app.modules.m09_audit.services.audit import set_actor
from app.socket_server.packet import Packet

logger = logging.getLogger(__name__)

COMMANDS: dict[str, "Command"] = {}
_rate_limiter = MovingWindowRateLimiter(MemoryStorage())


@dataclass(frozen=True)
class Command:
    name: str
    handler: Callable
    roles: tuple[str, ...] | None
    public: bool
    data: TypeAdapter | None
    returns: TypeAdapter | None
    rate: str | None


@dataclass
class Login:
    """Trang thai dang nhap cua MOT ket noi socket: dang nhap mot lan, dung cho ca ket noi."""
    token: str | None = None
    email: str = ""
    role: str = ""

    def accept(self, token: str, user: models.User) -> None:
        self.token, self.email, self.role = token, user.email, user.role

    def clear(self) -> None:
        self.token, self.email, self.role = None, "", ""


@dataclass
class Context:
    """Moi thu ham xu ly can: phien CSDL, nguoi goi, tep nhan duoc."""
    db: Session
    ip: str
    login: Login
    files: list[ReceivedFile] = field(default_factory=list)
    user: models.User | None = None
    token_payload: dict | None = None

    # Hai thuoc tinh duoi dap ung app.core.transport.Caller ma tang nghiep vu dang dung.
    @property
    def client(self) -> SimpleNamespace:
        return SimpleNamespace(host=self.ip)

    @property
    def state(self) -> SimpleNamespace:
        return SimpleNamespace(token_payload=self.token_payload)

    def one_file(self) -> ReceivedFile:
        if len(self.files) != 1 or not self.files[0].content:
            raise BadRequestError("Lenh nay can gui kem dung mot tep")
        return self.files[0]


@dataclass
class Reply:
    data: Any = None
    files: list[ReceivedFile] = field(default_factory=list)
    total: int | None = None


class PageFilter(BaseModel):
    """O tim kiem va phan trang cua cac lenh DANH_SACH_...; bo trong limit = lay het."""
    q: str | None = None
    limit: int | None = None
    offset: int = 0


def only(schema: type[BaseModel], data: BaseModel) -> Any:
    """Lay phan du lieu nghiep vu can ra khoi du lieu cua lenh (bo khoa nhu unit_id).

    Truong client khong gui van duoc coi la "khong gui": lenh sua chi doi cac truong co gui."""
    return schema.model_validate(data.model_dump(include=set(schema.model_fields), exclude_unset=True))


def command(name: str, *, roles: tuple[str, ...] | None = None, public: bool = False,
            data: Any = None, returns: Any = None, rate: str | None = None):
    def register(handler: Callable) -> Callable:
        if name in COMMANDS:
            raise RuntimeError(f"Lenh {name} bi khai bao hai lan")
        COMMANDS[name] = Command(name, handler, roles, public,
                                 TypeAdapter(data) if data is not None else None,
                                 TypeAdapter(returns) if returns is not None else None, rate)
        return handler

    return register


def reset_rate_limits() -> None:
    _rate_limiter.storage.reset()


def execute(packet: Packet, *, ip: str, login: Login,
            session_factory: Callable[[], Session]) -> tuple[dict, list[ReceivedFile]]:
    """Xu ly mot goi tin yeu cau -> (chuoi tra loi, tep tra loi). Khong bao gio nem loi ra ngoai:
    moi loi deu thanh goi tin trang_thai = "LOI" de client luon nhan duoc cau tra loi."""
    name = packet.text.get("lenh")
    head = {"ma": packet.text.get("ma"), "lenh": name}
    try:
        reply = _run(name, packet, ip, login, session_factory)
    except AppError as exc:
        return {**head, "trang_thai": "LOI", "ma_loi": exc.code, "thong_bao": exc.detail}, []
    except ValidationError as exc:
        return {**head, "trang_thai": "LOI", "ma_loi": "validation_error",
                "thong_bao": _describe(exc)}, []
    except IntegrityError as exc:
        # Luoi an toan: vi pham rang buoc CSDL chua duoc nghiep vu kiem tra truoc.
        logger.warning("IntegrityError khi xu ly %s: %s", name, exc.orig)
        return {**head, "trang_thai": "LOI", "ma_loi": "conflict",
                "thong_bao": "Du lieu bi trung hoac dang duoc su dung o noi khac"}, []
    except Exception:
        logger.exception("Loi khong luong truoc khi xu ly lenh %s", name)
        return {**head, "trang_thai": "LOI", "ma_loi": "internal_error",
                "thong_bao": "May chu gap loi, vui long thu lai sau"}, []

    text = {**head, "trang_thai": "OK", "du_lieu": reply.data}
    if reply.total is not None:
        text["tong_so"] = reply.total
    return text, reply.files


def _run(name: Any, packet: Packet, ip: str, login: Login,
         session_factory: Callable[[], Session]) -> Reply:
    cmd = COMMANDS.get(name) if isinstance(name, str) else None
    if cmd is None:
        raise BadRequestError(f"Server khong co lenh {name!r}", code="unknown_command")
    if cmd.rate and not _rate_limiter.hit(parse(cmd.rate), cmd.name, ip):
        raise TooManyRequestsError("Thao tac qua nhieu lan, vui long thu lai sau it phut")

    db = session_factory()
    try:
        ctx = Context(db=db, ip=ip, login=login, files=packet.files)
        if not cmd.public:
            _authorize(cmd, ctx)
        args = []
        if cmd.data is not None:
            args.append(cmd.data.validate_python(packet.text.get("du_lieu") or {}))
        result = cmd.handler(ctx, *args)
        if inspect.iscoroutine(result):
            result = asyncio.run(result)
        reply = result if isinstance(result, Reply) else Reply(result)
        if cmd.returns is not None:
            # Doi ORM/schema -> JSON trong luc phien CSDL con mo (quan he ORM tai tre).
            value = cmd.returns.validate_python(reply.data, from_attributes=True)
            reply.data = cmd.returns.dump_python(value, mode="json")
        return reply
    finally:
        db.close()


def _authorize(cmd: Command, ctx: Context) -> None:
    """Kiem tra lai token o MOI lenh: doi mat khau hoac dang xuat noi khac co hieu luc ngay."""
    if ctx.login.token is None:
        raise UnauthorizedError("Ket noi nay chua dang nhap")
    try:
        ctx.user, ctx.token_payload = authenticate_token(ctx.db, ctx.login.token)
    except UnauthorizedError:
        ctx.login.clear()
        raise
    set_actor(ctx.db, ctx.user, ctx)
    if cmd.roles is not None and ctx.user.role not in cmd.roles:
        raise ForbiddenError("Khong du quyen")


def _describe(exc: ValidationError) -> str:
    parts = []
    for err in exc.errors():
        message = err["msg"].removeprefix("Value error, ")
        where = ".".join(str(p) for p in err["loc"])
        parts.append(message if err["type"] == "value_error" or not where else f"{where}: {message}")
    return "; ".join(parts)
