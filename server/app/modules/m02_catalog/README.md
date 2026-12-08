# MOD-02 - Danh muc

| Thong tin | Noi dung |
|---|---|
| Nguoi phu trach | TV2 - @nguyenthai9351-code |
| Pham vi | Don vi, can bo, dia diem va phong hoc |

## MVC

| Thanh phan | Vi tri |
|---|---|
| Model | `models.py`; repositories truy cap CSDL |
| View | `schemas.py` (unit/staff and location/room payloads); client `views/` |
| Controller | `socket_controller.py`; client `controllers/catalog_api.dart` |
| Nghiep vu | `services/` |

## Lệnh socket (17)

Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; dấu `?` là trường không bắt buộc.

| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |
|---|---|---|---|
| `DANH_SACH_DON_VI` | Danh sách đơn vị | `type`? | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Ban ngành, Giảng viên |
| `THEM_DON_VI` | Thêm đơn vị | `code`, `name`, `type` | Quản trị viên |
| `SUA_DON_VI` | Sửa mã, tên đơn vị | `unit_id`, `code`?, `name`? | Quản trị viên |
| `XOA_DON_VI` | Xóa đơn vị chưa dùng | `unit_id` | Quản trị viên |
| `DANH_SACH_CAN_BO` | Tìm cán bộ | `q`?, `limit`?, `offset`?, `unit_id`? | Quản trị viên |
| `THEM_CAN_BO` | Thêm tài khoản cán bộ | `email`, `password`, `full_name`, `unit_id`, `position`?, `faculty_leader`? | Quản trị viên |
| `SUA_CAN_BO` | Sửa hồ sơ cán bộ | `staff_id`, `full_name`?, `unit_id`?, `position`?, `faculty_leader`? | Quản trị viên |
| `XOA_CAN_BO` | Xóa cán bộ | `staff_id` | Quản trị viên |
| `DANH_SACH_DIA_DIEM` | Danh sách địa điểm điểm danh | – | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `THEM_DIA_DIEM` | Thêm địa điểm | `code`, `name`, `latitude`, `longitude`, `radius_m`?, `is_default`? | Quản trị viên, P. Đào tạo |
| `SUA_DIA_DIEM` | Sửa địa điểm, tọa độ, bán kính | `location_id`, `code`?, `name`?, `latitude`?, `longitude`?, `radius_m`?, `is_default`? | Quản trị viên, P. Đào tạo |
| `XOA_DIA_DIEM` | Xóa địa điểm | `location_id` | Quản trị viên, P. Đào tạo |
| `DANH_SACH_PHONG` | Tìm phòng học | `location_id`?, `building`?, `q`?, `only_active`? | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `DANH_SACH_TOA_NHA` | Danh sách tòa nhà | – | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `THEM_PHONG` | Thêm phòng học | `code`, `name`, `location_id`, `building`?, `floor`?, `capacity`?, `latitude`?, `longitude`?, `radius_m`?, `is_active`? | Quản trị viên, P. Đào tạo |
| `SUA_PHONG` | Sửa phòng học | `room_id`, `code`?, `name`?, `location_id`?, `building`?, `floor`?, `capacity`?, `latitude`?, `longitude`?, `radius_m`?, `is_active`? | Quản trị viên, P. Đào tạo |
| `XOA_PHONG` | Xóa phòng chưa xếp lịch | `room_id` | Quản trị viên, P. Đào tạo |

## Bang co so du lieu

`units`, `staff`, `locations`, `rooms`.

## Quy tac nghiep vu

- Vai tro can bo duoc suy ra tu loai don vi. Chi `ROLE_ADMIN` duoc ghi don vi va can bo; `ACADEMIC_MANAGERS` (Quan tri vien va Phong Dao tao) duoc ghi dia diem va phong.
- Phong dang duoc dung trong lich hoc khong the xoa; co the danh dau ngung su dung.
- Dia diem mac dinh duoc ap dung cho lich khong gan dia diem rieng. Toa do va ban kinh phong tuan theo gioi han xac thuc GPS.
