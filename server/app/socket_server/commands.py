"""Gom socket_controller cua cac mo-dun: import la dang ky lenh vao bang COMMANDS.

MOD-10 la khung giao dien cua client nen khong co lenh o server.
"""
from app.modules.m01_auth import socket_controller as m01_auth  # noqa: F401
from app.modules.m02_catalog import socket_controller as m02_catalog  # noqa: F401
from app.modules.m03_training import socket_controller as m03_training  # noqa: F401
from app.modules.m04_learners import socket_controller as m04_learners  # noqa: F401
from app.modules.m05_faces import socket_controller as m05_faces  # noqa: F401
from app.modules.m06_attendance import socket_controller as m06_attendance  # noqa: F401
from app.modules.m07_notifications import socket_controller as m07_notifications  # noqa: F401
from app.modules.m08_reports import socket_controller as m08_reports  # noqa: F401
from app.modules.m09_audit import socket_controller as m09_audit  # noqa: F401
# Hai mo-dun dang ky su kien SQLAlchemy khi duoc import (ghi nhat ky, sinh thong bao phu huynh).
from app.modules.m07_notifications.services import parent_notify  # noqa: F401
from app.modules.m09_audit.services import audit  # noqa: F401
