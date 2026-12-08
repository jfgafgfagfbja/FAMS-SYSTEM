# MOD-04 - Người học

| Mục | Nội dung |
|---|---|
| Người phụ trách | TV3 - GitHub [@YNCoder205](https://github.com/YNCoder205) |
| Phạm vi | Hồ sơ sinh viên, phụ huynh, liên kết cha/mẹ-con, đồng ý sử dụng dữ liệu khuôn mặt |
| Chức năng | Quản lý sinh viên/phụ huynh, phân trang và tra cứu, consent sinh trắc |

## MVC

| Tệp | Vai trò |
|---|---|
| `models.py` | `Student`, `Parent`, `ParentStudent` |
| `repositories/` | Truy vấn hồ sơ, liên kết và danh sách |
| `schemas/` | Schema JSON sinh viên và phụ huynh |
| `services/` | Nghiệp vụ hồ sơ, consent, liên kết và mapper `Student` |
| `socket_controller.py` | Controller: nhận lệnh từ client qua socket |

Client đặt tại `client/lib/modules/m04_learners/`: `views/` chứa trang sinh viên, phụ huynh, con và form consent; `controllers/learners_api.dart` chứa `StudentsApi`, `ParentsApi`.

## Lệnh socket (22)

Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; dấu `?` là trường không bắt buộc.

| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |
|---|---|---|---|
| `DANH_SACH_SINH_VIEN` | Tìm sinh viên trong phạm vi được xem | `q`?, `limit`?, `offset`?, `faculty_id`? | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `XEM_SINH_VIEN` | Hồ sơ một sinh viên | `student_id` | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `HO_SO_SINH_VIEN_CUA_TOI` | Hồ sơ sinh viên của chính mình | – | Mọi tài khoản |
| `THEM_SINH_VIEN` | Thêm sinh viên | `email`, `password`, `full_name`, `student_code`, `major`?, `cohort`?, `faculty_id`? | Quản trị viên, P. CTSV |
| `SUA_SINH_VIEN` | Sửa hồ sơ sinh viên | `student_id`, `full_name`?, `major`?, `cohort`?, `faculty_id`? | Quản trị viên, P. CTSV |
| `XOA_SINH_VIEN` | Xóa sinh viên | `student_id` | Quản trị viên, P. CTSV |
| `CHUYEN_CAN_CUA_TOI` | Chuyên cần chi tiết từng buổi của chính mình | `semester`? | Mọi tài khoản |
| `CHUYEN_CAN_SINH_VIEN` | Chuyên cần chi tiết của một sinh viên | `semester`?, `student_id` | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa |
| `NOI_DUNG_DONG_Y` | Nội dung phiếu đồng ý dùng dữ liệu khuôn mặt | – | Mọi tài khoản |
| `DONG_Y_SINH_TRAC` | Ghi nhận đồng ý (tự xác nhận hoặc bản giấy) | `student_id`, `agreed`, `version`, `method`? | Mọi tài khoản |
| `RUT_DONG_Y` | Rút đồng ý, xóa dữ liệu khuôn mặt | `student_id` | Mọi tài khoản |
| `DANH_SACH_PHU_HUYNH` | Tìm phụ huynh | `q`?, `limit`?, `offset`? | Quản trị viên, P. CTSV, P. Đào tạo |
| `THEM_PHU_HUYNH` | Thêm tài khoản phụ huynh | `email`, `password`, `full_name`, `phone`? | Quản trị viên, P. CTSV |
| `SUA_PHU_HUYNH` | Sửa hồ sơ phụ huynh | `parent_id`, `full_name`?, `phone`? | Quản trị viên, P. CTSV |
| `XOA_PHU_HUYNH` | Xóa phụ huynh | `parent_id` | Quản trị viên, P. CTSV |
| `DANH_SACH_CON` | Các con đã liên kết với phụ huynh | `parent_id` | Quản trị viên, P. CTSV, P. Đào tạo |
| `LIEN_KET_CON` | Liên kết phụ huynh với sinh viên | `parent_id`, `student_code` | Quản trị viên, P. CTSV |
| `BO_LIEN_KET_CON` | Bỏ liên kết | `student_id`, `parent_id` | Quản trị viên, P. CTSV |
| `TUY_CHON_THONG_BAO` | Xem tùy chọn nhận thông báo | – | Phụ huynh |
| `SUA_TUY_CHON_THONG_BAO` | Đổi tùy chọn nhận thông báo | `notify_email`?, `notify_present`? | Phụ huynh |
| `CON_CUA_TOI` | Danh sách con của phụ huynh | – | Phụ huynh |
| `CHUYEN_CAN_CUA_CON` | Chuyên cần của con | `semester`?, `student_id` | Phụ huynh |

## CSDL

`students`, `parents`, `parent_students`.

## Quy tắc nghiệp vụ

- Sinh viên/nhân viên ghi consent theo phiên bản hiện hành.
- Chỉ sinh viên tự consent cho chính mình; nhân viên chỉ nhập consent bản giấy.
- Rút consent xóa toàn bộ embedding khuôn mặt của sinh viên.
- Liên kết phụ huynh-sinh viên không trùng lặp.
