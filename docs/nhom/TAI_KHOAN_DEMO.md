# Tài khoản mẫu để demo

Tạo bởi `server/seed.py`, dùng để đăng nhập trên **client**. Menu bên trái tự đổi theo tài khoản; mọi tài khoản đều có thêm trang
*Tài khoản* (đổi mật khẩu, giao diện sáng / tối, trạng thái kết nối).

| Vai trò | Email | Mật khẩu | Các trang xem được |
|---|---|---|---|
| **Quản trị viên** | `admin@fams.edu.vn` | `admin123` | Tổng quan, Lớp học phần, Lịch học, Phòng học, Địa điểm điểm danh, Phiên điểm danh, Báo cáo, Đơn xin phép, Sinh viên, Giảng viên, Phụ huynh, Đơn vị, Cán bộ phòng ban, Nhật ký hệ thống |
| **Giảng viên** | `gv01@fams.edu.vn` | `gv123` | Trang chủ (nút *Mở phiên*), Lịch dạy, Lớp của tôi, Phiên điểm danh, Duyệt đơn xin phép, Báo cáo, Thông báo |
| **Sinh viên** (đã có khuôn mặt sau khi chạy `chuan_bi_demo.bat`) | `sv01@fams.edu.vn` | `sv123` | Trang chủ, Lịch học, Chuyên cần, Đơn xin phép, Khuôn mặt, Thông báo |
| **Sinh viên** (chưa đăng ký khuôn mặt) | `sv02@fams.edu.vn` | `sv123` | Như trên; trang *Khuôn mặt* bắt đầu từ phiếu đồng ý |
| **Phụ huynh** (của sv01) | `ph01@fams.edu.vn` | `ph123` | Con em, Thông báo |
| **Phòng Đào tạo** | `pdt01@fams.edu.vn` | `pdt12345` | Tổng quan, Lớp học phần, Lịch học, Phòng học, Địa điểm điểm danh, Giảng viên, Phiên điểm danh, Báo cáo, Sinh viên, Phụ huynh |
| **Phòng Công tác sinh viên** | `ctsv01@fams.edu.vn` | `ctsv1234` | Tổng quan, Sinh viên & duyệt phép, **Duyệt khuôn mặt** (chỉ vai trò này có), Phụ huynh, Đơn xin phép, Báo cáo, Phiên điểm danh, Lớp học phần |
| **Văn phòng Khoa** | `khoa.cntt@fams.edu.vn` | `khoa1234` | Tổng quan Khoa, Lớp học phần, Lịch học, Sinh viên, Giảng viên, Phiên điểm danh, Báo cáo |
| **Lãnh đạo Khoa** | `ldk.cntt@fams.edu.vn` | `ldk12345` | Tổng quan Khoa, Báo cáo & cảnh báo, Duyệt đơn xin phép, Sinh viên & duyệt phép, Phiên điểm danh, Lớp học phần, Giảng viên, Nhật ký Khoa |
| **Ban ngành** | `ban01@fams.edu.vn` | `ban12345` | Thống kê tổng hợp (chỉ số liệu, không có tên hay ảnh) |

Nhập sai 5 lần trong 5 phút thì tài khoản bị khóa tạm.

## Thứ tự đăng nhập gợi ý khi demo

1. `gv01`: mở phiên → gửi ảnh, server nhận diện → đóng phiên.
2. `ph01`: mở *Thông báo*, thấy tin điểm danh của con vừa gửi tới.
3. `admin`: *Tổng quan* (biểu đồ), *Báo cáo* (xuất Excel), *Nhật ký hệ thống*.

Đây là mật khẩu đăng nhập client, khác với mật khẩu cơ sở dữ liệu (`DATABASE_URL` trong `server/.env`).
