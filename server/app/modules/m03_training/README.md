# MOD-03 — Đào tạo (`m03_training`)

## 1. Thông tin chung
* **Tên mô-đun:** MOD-03 — Quản lý Đào tạo (Giảng viên, Lớp học phần, Ghi danh, Lịch học)
* **Người phụ trách:** `@dphu05` (TV5)
* **Issue liên quan:** `#5` — Tổ chức mã nguồn theo kiến trúc MVC theo từng mô-đun

---

## 2. Cấu trúc M–V–C (Model – View – Controller)

| Thành phần | Vị trí trong dự án | Vai trò & tệp mã nguồn |
| :--- | :--- | :--- |
| **Model** | `server/app/modules/m03_training/` | • `models.py`: Định nghĩa ORM `Lecturer`, `Class`, `Enrollment`, `Schedule`<br>• `lecturers_schemas.py`, `classes_schemas.py`, `schedules_schemas.py`: Schema Pydantic xác thực dữ liệu vào/ra |
| **View** | `client/lib/modules/m03_training/views/` | • `lecturers_page.dart`: Quản lý danh sách giảng viên<br>• `classes_page.dart`: Quản lý danh sách lớp học phần<br>• `class_detail_page.dart`: Chi tiết lớp học phần & danh sách sinh viên ghi danh<br>• `schedules_page.dart`: Quản lý & xếp lịch học<br>• `week_schedule_page.dart`: Xem thời khóa biểu theo tuần<br>• `schedule_pdf.dart`: Xuất lịch học tuần ra định dạng PDF |
| **Controller** | • `server/app/modules/m03_training/`<br>• `client/lib/modules/m03_training/controllers/` | • **Server Controller:** `socket_controller.py`<br>• **Server Service & Repository:** `lecturer_service.py`, `class_service.py`, `schedule_service.py`, `lecturer_repository.py`, `class_repository.py`, `schedule_repository.py`<br>• **Client Controller:** `training_api.dart` (`LecturersApi`, `ClassesApi`, `SchedulesApi`) |

---

## 3. Lệnh socket (19)

Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; dấu `?` là trường không bắt buộc.

| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |
|---|---|---|---|
| `LICH_DAY_HOM_NAY` | Lịch dạy hôm nay của giảng viên | – | Giảng viên |
| `DANH_SACH_GIANG_VIEN` | Tìm giảng viên | `q`?, `limit`?, `offset`?, `faculty_id`? | Quản trị viên, P. Đào tạo, VP Khoa, Lãnh đạo Khoa |
| `THEM_GIANG_VIEN` | Thêm giảng viên | `email`, `password`, `full_name`, `lecturer_code`, `department`?, `faculty_id`? | Quản trị viên, P. Đào tạo |
| `SUA_GIANG_VIEN` | Sửa hồ sơ giảng viên | `lecturer_id`, `full_name`?, `department`?, `faculty_id`? | Quản trị viên, P. Đào tạo |
| `XOA_GIANG_VIEN` | Xóa giảng viên | `lecturer_id` | Quản trị viên, P. Đào tạo |
| `DANH_SACH_LOP` | Tìm lớp học phần trong phạm vi được xem | `q`?, `limit`?, `offset`?, `semester`?, `faculty_id`? | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `XEM_LOP` | Chi tiết lớp học phần | `class_id` | Mọi tài khoản |
| `THEM_LOP` | Thêm lớp học phần | `class_code`, `subject_name`, `lecturer_id`, `semester`, `faculty_id`? | Quản trị viên, P. Đào tạo, VP Khoa |
| `SUA_LOP` | Sửa lớp học phần | `class_id`, `class_code`?, `subject_name`?, `lecturer_id`?, `semester`?, `faculty_id`? | Quản trị viên, P. Đào tạo, VP Khoa |
| `XOA_LOP` | Xóa lớp học phần | `class_id` | Quản trị viên, P. Đào tạo, VP Khoa |
| `SINH_VIEN_CUA_LOP` | Sinh viên của lớp | `class_id` | Mọi tài khoản |
| `GHI_DANH` | Ghi danh sinh viên vào lớp | `class_id`, `student_id` | Quản trị viên, P. Đào tạo |
| `HUY_GHI_DANH` | Hủy ghi danh | `class_id`, `student_id` | Quản trị viên, P. Đào tạo |
| `LICH_CUA_LOP` | Lịch học của lớp | `class_id` | Mọi tài khoản |
| `THEM_LICH` | Xếp lịch học | `class_id`, `weekday`, `start_time`, `end_time`, `room_id`?, `room`?, `location_id`? | Quản trị viên, P. Đào tạo |
| `SUA_LICH` | Sửa lịch học | `schedule_id`, `weekday`?, `start_time`?, `end_time`?, `room_id`?, `room`?, `location_id`? | Quản trị viên, P. Đào tạo |
| `XOA_LICH` | Xóa lịch học | `schedule_id` | Quản trị viên, P. Đào tạo |
| `DANH_SACH_LICH` | Tìm lịch học toàn trường | `q`?, `limit`?, `offset`? | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa |
| `LICH_TUAN` | Lịch học, lịch dạy theo tuần | `start`? | Mọi tài khoản |

---

## 4. Bảng Cơ sở dữ liệu (CSDL)

| Tên bảng | Model tương ứng | Mô tả |
| :--- | :--- | :--- |
| `lecturers` | `Lecturer` | Lưu thông tin giảng viên (mã giảng viên, họ tên, bộ môn/khoa, liên kết tài khoản người dùng) |
| `classes` | `Class` | Lưu thông tin lớp học phần (mã lớp, tên học phần, học kỳ, giảng viên phụ trách) |
| `enrollments` | `Enrollment` | Bảng trung gian ghi danh sinh viên (`student_id`) vào lớp học phần (`class_id`) |
| `schedules` | `Schedule` | Lưu thông tin lịch học từng buổi của lớp (ngày học, khung giờ/tiết học, phòng học) |

---

## 5. Quy tắc nghiệp vụ & Phân quyền

1. **Chống trùng phòng học khi xếp lịch:**
   * Khi tạo mới (`THEM_LICH`) hoặc cập nhật (`SUA_LICH`) một buổi học, hệ thống kiểm tra phòng học (`room`) trong cùng ngày và khoảng thời gian trùng lắp. Nếu phòng đã có lớp khác sử dụng, hệ thống từ chối thao tác và trả về lỗi xung đột.
2. **Phân quyền ghi danh và xếp lịch:**
   * Chỉ **Quản trị viên** và **Phòng Đào tạo** được ghi danh sinh viên vào lớp (`enrollments`) và xếp / sửa lịch học (`schedules`). Tạo / sửa / xóa lớp học phần có thêm **Văn phòng Khoa**, trong phạm vi Khoa mình.
   * Giảng viên, sinh viên và phụ huynh chỉ có quyền xem thời khóa biểu tuần và xuất lịch PDF theo phạm vi dữ liệu của mình.
3. **Ngưỡng cảnh báo chuyên cần (liên kết nghiệp vụ với MOD-08):**
   * Dữ liệu lớp học phần, ghi danh và lịch học của MOD-03 là cơ sở để tính tỷ lệ vắng mặt; sinh viên vắng từ **20%** số buổi trở lên sẽ kích hoạt cảnh báo chuyên cần ở mô-đun báo cáo.

---

## 6. Kiểm thử (Tests)
* Thư mục kiểm thử: `server/tests/m03_training/`
  * `test_admin_crud.py`
  * `test_admin_management.py`
  * `test_week_schedule.py`
* Lệnh chạy kiểm thử:
  ```bash
  cd server
  pytest tests/m03_training -q