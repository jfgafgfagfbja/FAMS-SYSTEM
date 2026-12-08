"""Doi loi nghiep vu (core/exceptions.py) thanh response HTTP cua ban cu:

    {"detail": "<thong bao cho nguoi dung>", "code": "<ma may doc>"}

Loi 422 (sai dinh dang du lieu) giu "detail" la danh sach loi tung truong nhu mac dinh cua FastAPI.
"""
import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import CODE_BY_STATUS, AppError

logger = logging.getLogger(__name__)


def error_response(status_code: int, detail, code: str | None = None,
                   headers: dict[str, str] | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"detail": detail, "code": code or CODE_BY_STATUS.get(status_code, "error")},
        headers=headers,
    )


async def _app_error(_request: Request, exc: AppError) -> JSONResponse:
    return error_response(exc.status_code, exc.detail, exc.code, exc.headers)


async def _http_error(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    # Loi do FastAPI/Starlette tu sinh: thieu token (401), sai duong dan (404), sai method (405)...
    return error_response(exc.status_code, exc.detail, headers=getattr(exc, "headers", None))


async def _validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    return error_response(422, jsonable_encoder(exc.errors()), "validation_error")


async def _integrity_error(request: Request, exc: IntegrityError) -> JSONResponse:
    """Luoi an toan: vi pham rang buoc DB chua duoc kiem tra truoc o service (trung khoa,
    khoa ngoai dang duoc tham chieu...) tra 409 thay vi 500."""
    logger.warning("IntegrityError tai %s %s: %s", request.method, request.url.path, exc.orig)
    return error_response(409, "Du lieu bi trung hoac dang duoc su dung o noi khac", "conflict")


async def _rate_limited(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    response = error_response(429, f"Rate limit exceeded: {exc.detail}", "too_many_requests")
    limiter = getattr(request.app.state, "limiter", None)
    view_limit = getattr(request.state, "view_rate_limit", None)
    if limiter is not None and view_limit is not None:
        response = limiter._inject_headers(response, view_limit)
    return response


async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Loi khong luong truoc tai %s %s", request.method, request.url.path)
    return error_response(500, "May chu gap loi, vui long thu lai sau", "internal_error")


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _app_error)
    app.add_exception_handler(StarletteHTTPException, _http_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(IntegrityError, _integrity_error)
    app.add_exception_handler(RateLimitExceeded, _rate_limited)
    app.add_exception_handler(Exception, _unhandled)
