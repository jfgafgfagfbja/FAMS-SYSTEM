# MOD-08 — Báo cáo, thống kê (`m08_reports`)

## 1. Thông tin chung
* **Tên mô-đun:** MOD-08 — Báo cáo, thống kê chuyên cần & cảnh báo
* **Người phụ trách:** `@dphu05` (TV5)
* **Issue liên quan:** `#5` — Tổ chức mã nguồn theo kiến trúc MVC theo từng mô-đun

---

## 2. Cấu trúc M–V–C (Model – View – Controller)

| Thành phần | Vị trí trong dự án | Vai trò & tệp mã nguồn |
| :--- | :--- | :--- |
| **Model** | `server/app/modules/m08_reports/` | • `reports_schemas.py`: Schema Pydantic cho báo cáo, thống kê chuyên cần, cảnh báo và xuất dữ liệu<br>*(Mô-đun không có bảng CSDL riêng, đọc/tổng hợp từ các bảng nghiệp vụ của hệ thống)* |
| **View** | `client/lib/modules/m08_reports/views/` | • `reports_page.dart`: Giao diện báo cáo & xuất dữ liệu cho giảng viên/nhân sự<br>• `overview_page.dart`: Tổng quan thống kê phòng đào tạo / đơn vị<br>• `my_attendance_page.dart`: Xem chuyên cần cá nhân của sinh viên<br>• `child_attendance_page.dart`: Phụ huynh theo dõi chuyên cần của con |
| **Controller** | • `server/app/modules/m08_reports/`<br>• `client/lib/modules/m08_reports/controllers/` | • **Server Controller:** `socket_controller.py`<br>• **Server Service & Repository:** `report_service.py`, `attendance_stats.py`, `report_repository.py`<br>• **Client Controller:** `report_api.dart` (`ReportsApi`) |

---

## 3. Lệnh socket (5)

Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; dấu `?` là trường không bắt buộc.

| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |
|---|---|---|---|
| `BAO_CAO_LOP` | Tỉ lệ vắng của từng sinh viên trong lớp | `class_id` | Mọi tài khoản |
| `CANH_BAO_VANG` | Sinh viên vượt ngưỡng vắng | `class_id` | Mọi tài khoản |
| `XUAT_EXCEL` | Xuất bảng điểm danh → trả **tệp Excel** | `class_id`, `semester` | Mọi tài khoản |
| `TONG_QUAN` | Thống kê theo học kỳ, theo Khoa | `semester`? | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Ban ngành |
| `BAO_CAO_CUA_TOI` | Tóm tắt chuyên cần theo lớp của mình | – | Mọi tài khoản |

---

## 4. Bảng Cơ sở dữ liệu (CSDL) liên quan
* Mô-đun `m08_reports` không tạo bảng riêng; dữ liệu thống kê được tổng hợp từ các bảng hiện có của hệ thống như `classes`, `enrollments`, `schedules`, phiên điểm danh / bản ghi điểm danh và hồ sơ sinh viên / phụ huynh.

---

## 5. Quy tắc nghiệp vụ & Phân quyền
1. **Ngưỡng cảnh báo chuyên cần (20%):**
   * Tính tỷ lệ vắng mặt của sinh viên dựa trên dữ liệu buổi học và điểm danh; khi tỷ lệ vắng đạt từ **20%** số buổi trở lên, hệ thống kích hoạt cảnh báo chuyên cần (gửi tới sinh viên và phụ huynh sau khi thống kê đóng phiên theo quy tắc nghiệp vụ hệ thống).
2. **Phân quyền xem báo cáo & dữ liệu cá nhân:**
   * Sinh viên chỉ xem được chuyên cần của chính mình; phụ huynh chỉ xem được dữ liệu chuyên cần của con thuộc phạm vi được phép; giảng viên và phòng đào tạo / quản trị xem báo cáo theo vai trò và phạm vi đơn vị/lớp phụ trách.
3. **Quy tắc nghiệp vụ liên quan (xếp lịch & ghi danh):**
   * Xếp lịch học kiểm tra chống trùng phòng học cùng ngày/khung giờ; thao tác ghi danh và xếp lịch thuộc phạm vi **Quản trị viên** và **Phòng Đào tạo**.

---

## 6. Kiểm thử (Tests)
* Thư mục kiểm thử: `server/tests/m08_reports/`
  * `test_reports.py`
  * `test_reports_export_and_warnings.py`
  * `test_my_attendance_detail.py`
* Lệnh chạy kiểm thử:
  ```bash
  cd server
  pytest tests/m08_reports -q