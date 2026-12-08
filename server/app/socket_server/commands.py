"""Gom cac socket_controller cua tung mo-dun: import la dang ky lenh vao bang COMMANDS.

Chuyen xong mo-dun nao thi them mot dong import o day.
"""
from app.modules.m01_auth import socket_controller as m01_auth  # noqa: F401
from app.modules.m03_training import socket_controller as m03_training  # noqa: F401
from app.modules.m06_attendance import socket_controller as m06_attendance  # noqa: F401
# Hai mo-dun dang ky su kien SQLAlchemy khi duoc import (ghi nhat ky, sinh thong bao phu huynh).
from app.modules.m07_notifications.services import parent_notify  # noqa: F401
from app.modules.m09_audit.services import audit  # noqa: F401
