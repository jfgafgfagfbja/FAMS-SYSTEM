"""Loi nghiep vu - KHONG phu thuoc giao thuc truyen (socket hay HTTP).

Service va tang phan quyen nem AppError. Lop giao tiep doi loi nay thanh goi tin tra loi:
  - server socket: app/socket_server/registry.py  -> {"trang_thai": "LOI", "ma_loi", "thong_bao"}
  - HTTP (ban cu, se bo): app/api/errors.py
"""

# Ma loi mac dinh theo loai loi, dung khi loi khong tu khai bao code rieng.
CODE_BY_STATUS = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    413: "payload_too_large",
    422: "validation_error",
    429: "too_many_requests",
    500: "internal_error",
    503: "service_unavailable",
}


class AppError(Exception):
    """Loi nghiep vu co the bao cho nguoi dung."""

    status_code = 400

    def __init__(self, detail: str, *, code: str | None = None,
                 headers: dict[str, str] | None = None):
        super().__init__(detail)
        self.detail = detail
        self.code = code or CODE_BY_STATUS.get(self.status_code, "error")
        self.headers = headers


class BadRequestError(AppError):
    status_code = 400


class UnauthorizedError(AppError):
    status_code = 401


class ForbiddenError(AppError):
    status_code = 403


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


class TooManyRequestsError(AppError):
    status_code = 429
