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
| Controller | `server/app/api/v1/endpoints/sessions.py`, `leave_requests.py`; client API tai `client/lib/modules/m06_attendance/controllers/attendance_api.dart` |

Nghiep vu server duoc tach thanh `services/`, truy cap du lieu qua `repositories/`, va schema request/response nam trong `schemas/`.

## API

Tat ca endpoint co tien to `/api/v1`.

| Method | Duong dan | Chuc nang |
|---|---|---|
| POST | `/sessions` | Mo phien diem danh |
| GET | `/sessions` | Liet ke phien theo pham vi quyen, trang thai va lop |
| GET | `/sessions/{session_id}` | Xem chi tiet phien |
| GET | `/sessions/{session_id}/checkin-info` | Lay thong tin phong cho sinh vien tu diem danh |
| GET | `/sessions/{session_id}/roster` | Danh sach sinh vien va trang thai diem danh |
| PATCH | `/sessions/{session_id}/close` | Dong phien, ghi vang/con phep cho sinh vien chua co record |
| POST | `/sessions/{session_id}/recognize` | Nhan dien frame camera lop hoc |
| POST | `/sessions/{session_id}/manual` | Giang vien xac nhan thu cong |
| POST | `/sessions/{session_id}/self-checkin` | Sinh vien tu diem danh bang anh va GPS |
| GET | `/sessions/{session_id}/records` | Lay cac record trong phien |
| PATCH | `/sessions/{session_id}/records/{record_id}` | Sua trang thai co ly do va luu audit |
| GET | `/sessions/{session_id}/records/{record_id}/audits` | Xem lich su sua record |
| POST | `/leave-requests` | Sinh vien gui don xin phep |
| GET | `/leave-requests` | Liet ke don trong pham vi quyen |
| PATCH | `/leave-requests/{leave_id}/approve` | Duyet don |
| PATCH | `/leave-requests/{leave_id}/reject` | Tu choi don voi ly do bat buoc |
| POST | `/leave-requests/{leave_id}/acknowledge` | Sinh vien xac nhan da nhan ket qua |

## Bang du lieu

| Model | Bang | Noi dung |
|---|---|---|
| `AttendanceSession` | `attendance_sessions` | Phien diem danh theo lich hoc va ngay |
| `AttendanceRecord` | `attendance_records` | Trang thai diem danh, anh bang chung va vi tri |
| `LeaveRequest` | `leave_requests` | Don xin phep, ket qua duyet va xac nhan cua sinh vien |

## Quy tac nghiep vu

- Mo phien chi cho ngay hien tai, dung thu cua lich hoc, tu 15 phut truoc gio bat dau den gio ket thuc; moi lich hoc chi co mot phien moi ngay.
- Khong nhan diem danh sau gio ket thuc tiet 30 phut. Tac vu nen kiem tra va tu dong dong phien moi 60 giay.
- Sinh vien duoc tinh di muon neu diem danh sau gio bat dau tiet hon 15 phut. Luong camera lop hoc can 2 frame nhan dien lien tiep theo cau hinh mac dinh.
- Tu diem danh yeu cau sinh vien da ghi danh va dong y su dung du lieu khuon mat. GPS doi chieu theo toa do rieng phong, dia diem cua phong, dia diem tren lich, roi den dia diem mac dinh. Khi bat buoc GPS, vi tri gia lap bi tu choi; sai so toi da la 100 m. Ban kinh rieng cua phong khong nho hon 50 m. Neu khong co geofence thi bo qua doi chieu vi tri.
- Khi dong phien, sinh vien chua co record duoc ghi `absent`, hoac `excused` neu don cho buoi do da duoc duyet. He thong thong ke lai va gui canh bao khi ti le vang khong tinh `excused` dat nguong 20%.
- Don xin phep chi danh cho buoi cua lop sinh vien da ghi danh; ngay xin phep phai dung thu lich hoc. Don qua khu chi duoc nop trong 7 ngay gan nhat; don tuong lai co the nop truoc. Ly do khong duoc de trong, va khong tao don trung cho cung sinh vien/lich/ngay.
- Giang vien day lop hoac Lanh dao Khoa duyet/tuchoi don; khi tu choi phai co ly do. Sinh vien duoc thong bao va xac nhan da nhan ket qua. Don duoc duyet truoc khi dong phien se tao record `excused`; neu da ghi `absent`, record duoc doi sang `excused` va co audit.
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