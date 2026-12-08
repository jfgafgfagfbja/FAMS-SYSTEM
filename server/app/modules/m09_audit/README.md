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
| Controller | `socket_controller.py`; client `controllers/audit_logs_api.dart` |
| Nghiep vu | `services/audit.py`, `services/audit_log_service.py`; `repositories/` |

## Lệnh socket (1)

Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; dấu `?` là trường không bắt buộc.

| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |
|---|---|---|---|
| `NHAT_KY_HE_THONG` | Tìm, lọc nhật ký thao tác | `q`?, `limit`?, `offset`?, `action`?, `success`?, `date_from`?, `date_to`? | Quản trị viên, Lãnh đạo Khoa |

## Bang co so du lieu

`audit_logs` ghi ai, hanh dong, doi tuong, thoi diem va IP; `attendance_audits` luu lich su sua trang thai diem danh.

## Quy tac nghiep vu

- SQLAlchemy `after_flush` tu dong ghi thay doi du lieu duoc theo doi; cac su kien khong sua du lieu duoc ghi tuong minh.
- Mat khau, OTP, token va vector khuon mat khong duoc ghi gia tri vao audit.
- Lanh dao khoa chi xem cac ban ghi thuoc pham vi khoa minh.
