# MOD-06: Diem danh va don xin phep

## Thong tin mo-dun

- Ma: MOD-06
- Nhanh du kien: `tv4/m06-attendance`
- Nguoi phu trach: TV4, `@vuong557`

## MVC

| Thanh phan | Trach nhiem |
|---|---|
| Model | `models.py`: phien diem danh, ket qua diem danh, don xin phep |
| View | `client/lib/modules/m06_attendance/views/`: quet camera, danh sach/chi tiet phien, tu diem danh, don xin phep va widget bang chung |
| Controller | `socket_controller.py` (nhan lenh tu client qua socket); client tai `client/lib/modules/m06_attendance/controllers/attendance_api.dart` |

Nghiep vu server duoc tach thanh `services/`, truy cap du lieu qua `repositories/`, va schema request/response nam trong `schemas/`.

## Lệnh socket (17)

Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; dấu `?` là trường không bắt buộc.

| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |
|---|---|---|---|
| `MO_PHIEN` | Mở phiên điểm danh | `schedule_id`, `session_date` | Giảng viên, Quản trị viên |
| `DANH_SACH_PHIEN` | Danh sách phiên | `status`?, `class_id`?, `limit`? | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `XEM_PHIEN` | Chi tiết phiên | `session_id` | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `DANH_SACH_LOP_PHIEN` | Danh sách lớp kèm trạng thái điểm danh | `session_id` | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `NHAN_DIEN` | Nhận diện khuôn mặt trong ảnh lớp học, ghi điểm danh | `session_id`, **1 ảnh** | Giảng viên, Quản trị viên |
| `XAC_NHAN_TAY` | Giảng viên xác nhận tay | `session_id`, `student_id` | Giảng viên, Quản trị viên |
| `DONG_PHIEN` | Đóng phiên, ghi vắng, tổng kết | `session_id` | Giảng viên, Quản trị viên |
| `THONG_TIN_TU_DIEM_DANH` | Phòng học của buổi trước khi tự điểm danh | `session_id` | Sinh viên |
| `TU_DIEM_DANH` | Sinh viên tự điểm danh bằng ảnh và vị trí | `session_id`, `latitude`?, `longitude`?, `accuracy`?, `is_mocked`?, **1 ảnh** | Sinh viên |
| `KET_QUA_PHIEN` | Kết quả điểm danh của phiên | `session_id` | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `SUA_KET_QUA` | Sửa kết quả, bắt buộc lý do | `session_id`, `record_id`, `status`, `reason` | Giảng viên, Quản trị viên, P. CTSV, Lãnh đạo Khoa |
| `LICH_SU_SUA_KET_QUA` | Lịch sử sửa một kết quả | `session_id`, `record_id` | Quản trị viên, P. Đào tạo, P. CTSV, VP Khoa, Lãnh đạo Khoa, Giảng viên |
| `DANH_SACH_DON_XIN_PHEP` | Đơn xin phép trong phạm vi được xem | `status`?, `class_id`?, `limit`? | Quản trị viên, P. CTSV, Giảng viên, Lãnh đạo Khoa, Sinh viên |
| `NOP_DON_XIN_PHEP` | Nộp đơn xin phép vắng | `schedule_id`, `absence_date`, `reason` | Sinh viên |
| `DUYET_DON` | Duyệt đơn | `leave_id`, `note`? | Giảng viên, Lãnh đạo Khoa |
| `TU_CHOI_DON` | Từ chối đơn, bắt buộc lý do | `leave_id`, `reason` | Giảng viên, Lãnh đạo Khoa |
| `XAC_NHAN_KET_QUA_DON` | Xác nhận đã nhận kết quả duyệt đơn | `leave_id` | Sinh viên |

## Bang du lieu

| Model | Bang | Noi dung |
|---|---|---|
| `AttendanceSession` | `attendance_sessions` | Phien diem danh theo lich hoc va ngay |
| `AttendanceRecord` | `attendance_records` | Trang thai diem danh, anh bang chung va vi tri |
| `LeaveRequest` | `leave_requests` | Don xin phep, ket qua duyet va xac nhan cua sinh vien |

## Quy tac nghiep vu

- Mo phien chi cho ngay hien tai, dung thu cua lich hoc, tu 15 phut truoc gio bat dau den gio ket thuc; moi lich hoc chi co mot phien moi ngay.
- Khong nhan diem danh sau gio ket thuc tiet 30 phut. Tac vu nen kiem tra va tu dong dong phien moi 60 giay.
- Sinh vien duoc tinh di muon neu diem danh sau gio bat dau tiet hon 15 phut. Luong camera lop hoc can nhan ra o 2 anh (khong can lien tiep) theo cau hinh mac dinh.
- Tu diem danh yeu cau sinh vien da ghi danh va dong y su dung du lieu khuon mat. GPS doi chieu theo toa do rieng phong, dia diem cua phong, dia diem tren lich, roi den dia diem mac dinh. Khi bat buoc GPS, vi tri gia lap bi tu choi; sai so toi da la 100 m. Ban kinh rieng cua phong khong nho hon 50 m. Neu khong co geofence thi bo qua doi chieu vi tri.
- Khi dong phien, sinh vien chua co record duoc ghi `absent`, hoac `excused` neu don cho buoi do da duoc duyet. He thong thong ke lai va gui canh bao khi ti le vang khong tinh `excused` dat nguong 20%.
- Don xin phep chi danh cho buoi cua lop sinh vien da ghi danh; ngay xin phep phai dung thu lich hoc. Don qua khu chi duoc nop trong 7 ngay gan nhat; don tuong lai co the nop truoc. Ly do khong duoc de trong, va khong tao don trung cho cung sinh vien/lich/ngay.
- Giang vien day lop hoac Lanh dao Khoa duyet / tu choi don; khi tu choi phai co ly do. Sinh vien duoc thong bao va xac nhan da nhan ket qua. Don duoc duyet truoc khi dong phien se tao record `excused`; neu da ghi `absent`, record duoc doi sang `excused` va co audit.
- Anh bang chung duoc luu duoi `EVIDENCE_DIR` va tac vu nen don anh qua han theo retention mac dinh 90 ngay. Tren cloud, thu muc nay la o dia tam; anh co the mat khi dich vu khoi dong lai hoac deploy lai, khong phai kho luu tru lau dai.

## Kiem thu

Test MOD-06:

- `test_session_lifecycle.py`
- `test_open_session_rules.py`
- `test_session_detail_and_records.py`
- `test_confirm_frames.py`
- `test_location_checkin.py`
- `test_leave_and_warnings.py`
- `test_evidence_cleanup.py`

Chay trong thu muc `server`:

```powershell
python -m pytest tests/m06_attendance/ -v
python -m pytest -q
```

Test can PostgreSQL va extension pgvector theo cau hinh trong `server/.env`.
