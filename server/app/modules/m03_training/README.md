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
| **Controller** | • `server/app/modules/m03_training/`<br>• `client/lib/modules/m03_training/controllers/` | • **Server Controller:** `lecturers_controller.py`, `classes_controller.py`, `schedules_controller.py`<br>• **Server Service & Repository:** `lecturer_service.py`, `class_service.py`, `schedule_service.py`, `lecturer_repository.py`, `class_repository.py`, `schedule_repository.py`<br>• **Client Controller:** `training_api.dart` (`TrainingApi`) |

---

## 3. Danh sách API chính (`api/v1`)

### 3.1. Giảng viên (`/lecturers`)
* `GET /api/v1/lecturers` — Lấy danh sách giảng viên (hỗ trợ tìm kiếm, phân trang)
* `POST /api/v1/lecturers` — Tạo mới hồ sơ giảng viên
* `GET /api/v1/lecturers/{lecturer_id}` — Xem chi tiết giảng viên
* `PUT /api/v1/lecturers/{lecturer_id}` — Cập nhật thông tin giảng viên
* `DELETE /api/v1/lecturers/{lecturer_id}` — Xóa giảng viên

### 3.2. Lớp học phần & Ghi danh (`/classes`)
* `GET /api/v1/classes` — Lấy danh sách lớp học phần
* `POST /api/v1/classes` — Tạo mới lớp học phần
* `GET /api/v1/classes/{class_id}` — Xem chi tiết lớp học phần và danh sách sinh viên
* `PUT /api/v1/classes/{class_id}` — Cập nhật thông tin lớp học phần
* `DELETE /api/v1/classes/{class_id}` — Xóa lớp học phần
* `POST /api/v1/classes/{class_id}/enrollments` — Ghi danh sinh viên vào lớp học phần
* `DELETE /api/v1/classes/{class_id}/enrollments/{student_id}` — Hủy ghi danh sinh viên khỏi lớp

### 3.3. Lịch học (`/schedules`)
* `GET /api/v1/schedules` — Lấy danh sách lịch học (hỗ trợ lọc theo tuần, lớp, giảng viên, sinh viên)
* `POST /api/v1/schedules` — Tạo mới buổi học / xếp lịch học
* `GET /api/v1/schedules/{schedule_id}` — Xem chi tiết buổi học
* `PUT /api/v1/schedules/{schedule_id}` — Cập nhật lịch học / đổi phòng / đổi giờ
* `DELETE /api/v1/schedules/{schedule_id}` — Xóa buổi học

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
   * Khi tạo mới (`POST /schedules`) hoặc cập nhật (`PUT /schedules/{schedule_id}`) một buổi học, hệ thống kiểm tra phòng học (`room`) trong cùng ngày và khoảng thời gian trùng lắp. Nếu phòng đã có lớp khác sử dụng, hệ thống từ chối thao tác và trả về lỗi xung đột.
2. **Phân quyền ghi danh và xếp lịch:**
   * Chỉ **Quản trị viên** và **Phòng Đào tạo** mới có quyền tạo/sửa/xóa lớp học phần, ghi danh sinh viên vào lớp (`enrollments`) và xếp/chỉnh sửa lịch học (`schedules`).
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