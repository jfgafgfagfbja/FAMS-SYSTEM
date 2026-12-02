# MOD-09 - Nhat ky he thong

| Thong tin | Noi dung |
|---|---|
| Nguoi phu trach | TV2 - @nguyenthai9351-code |
| Pham vi | Nhat ky thao tac tu dong va truy van audit |

## MVC

| Thanh phan | Vi tri |
|---|---|
| Model | `models.py` |
| View | `schemas.py`; client `views/audit_logs_page.dart` |
| Controller | `controllers/audit_logs_controller.py`; client `controllers/audit_logs_api.dart` |
| Nghiep vu | `services/audit.py`, `services/audit_log_service.py`; `repositories/` |

## API

| Method | Duong dan | Chuc nang |
|---|---|---|
| GET | `/api/v1/audit-logs` | Loc va phan trang nhat ky (admin / lanh dao khoa) |

## Bang co so du lieu

`audit_logs` ghi ai, hanh dong, doi tuong, thoi diem va IP; `attendance_audits` luu lich su sua trang thai diem danh.

## Quy tac nghiep vu

- SQLAlchemy `after_flush` tu dong ghi thay doi du lieu duoc theo doi; cac su kien khong sua du lieu duoc ghi tuong minh.
- Mat khau, OTP, token va vector khuon mat khong duoc ghi gia tri vao audit.
- Lanh dao khoa chi xem cac ban ghi thuoc pham vi khoa minh.
