"""Gom model cua cac mo-dun: `from app.db import models; models.X`, va de Alembic thay du 22 bang."""
from app.modules.m01_auth.models import (  # noqa: F401
    FACULTY_ROLES, ROLE_ADMIN, ROLE_AFFAIRS, ROLE_BOARD, ROLE_FACULTY, ROLE_FACULTY_LEADER,
    ROLE_LECTURER, ROLE_PARENT, ROLE_STUDENT, ROLE_TRAINING, STAFF_ROLES, PasswordReset, RefreshToken,
    RevokedToken, User)
from app.modules.m02_catalog.models import (  # noqa: F401
    ROLE_BY_UNIT_TYPE,
    UNIT_AFFAIRS,
    UNIT_BOARD,
    UNIT_FACULTY,
    UNIT_TRAINING,
    Location,
    Room,
    Staff,
    Unit,
)
from app.modules.m03_training.models import Class, Enrollment, Lecturer, Schedule  # noqa: F401
from app.modules.m04_learners.models import Parent, ParentStudent, Student  # noqa: F401
from app.modules.m05_faces.models import FaceEmbedding  # noqa: F401
from app.modules.m06_attendance.models import AttendanceRecord, AttendanceSession, LeaveRequest  # noqa: F401
from app.modules.m07_notifications.models import Notification  # noqa: F401
from app.modules.m09_audit.models import AttendanceAudit, AuditLog  # noqa: F401
