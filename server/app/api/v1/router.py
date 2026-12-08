"""Gom moi controller cua API v1 (gan tien to settings.API_PREFIX trong main.py)."""
from fastapi import APIRouter

# Mo-dun da chuyen sang app/modules/ (MVC theo mo-dun)
from app.modules.m01_auth import controller as auth
from app.modules.m01_auth import health_controller as health
from app.modules.m01_auth import media_controller as media
from app.modules.m03_training import (
    classes_controller as classes,
    lecturers_controller as lecturers,
    schedules_controller as schedules,
)
from app.modules.m04_learners.api.v1.endpoints import parents, students
from app.modules.m05_faces.api.v1.endpoints import faces
from app.modules.m02_catalog.controllers import (locations_controller as locations,
                                                 rooms_controller as rooms,
                                                 staff_controller as staff,
                                                 units_controller as units)
from app.modules.m07_notifications.controllers import notifications_controller as notifications
from app.modules.m09_audit.controllers import audit_logs_controller as audit_logs
from app.modules.m06_attendance.controllers import (leave_requests_controller as leave_requests,
                                                    sessions_controller as sessions)
from app.modules.m08_reports import reports_controller as reports

api_router = APIRouter()

for module in (health, auth, units, staff, locations, rooms, lecturers, classes, schedules,
               students, parents, faces, sessions, leave_requests, reports, notifications, audit_logs,
               media):
    api_router.include_router(module.router)

# Mo ta nhom endpoint tren Swagger UI (/docs).
OPENAPI_TAGS = [
    {"name": "health", "description": "Kiem tra suc khoe dich vu"},
    {"name": "auth", "description": "PH1 - Dang nhap, token, mat khau, thong tin tai khoan"},
    {"name": "units", "description": "PH2 - Don vi (Khoa, phong, ban)"},
    {"name": "staff", "description": "PH2 - Tai khoan can bo"},
    {"name": "locations", "description": "PH2 - Dia diem diem danh (toa do, ban kinh)"},
    {"name": "rooms", "description": "PH2 - Phong hoc"},
    {"name": "lecturers", "description": "PH3 - Giang vien, lich day hom nay"},
    {"name": "classes", "description": "PH3 - Lop hoc phan, ghi danh, lich hoc cua lop"},
    {"name": "schedules", "description": "PH3 - Tra cuu lich, lich tuan"},
    {"name": "students", "description": "PH4 - Sinh vien, dong y sinh trac, chuyen can 1 SV"},
    {"name": "parents", "description": "PH4/PH7/PH8 - Phu huynh, lien ket con, tuy chon thong bao"},
    {"name": "faces", "description": "PH5 - Dang ky khuon mat, P.CTSV duyet, SV xac nhan ket qua"},
    {"name": "attendance", "description": "PH6 - Phien diem danh, quet camera, tu diem danh, sua ket qua"},
    {"name": "leave", "description": "PH6 - Don xin phep vang: SV nop, GV lop / Lanh dao Khoa duyet, "
                                     "SV xac nhan ket qua"},
    {"name": "reports", "description": "PH8 - Thong ke, canh bao vang, xuat Excel"},
    {"name": "notifications", "description": "PH7 - Hop thu thong bao (phu huynh, sinh vien, giang vien)"},
    {"name": "audit", "description": "PH9 - Nhat ky he thong"},
    {"name": "media", "description": "Anh bang chung qua URL co chu ky"},
]
