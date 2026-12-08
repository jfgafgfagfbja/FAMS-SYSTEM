# Client theo mô-đun (MVC)

Mỗi thư mục `mXX_<ten>/` là một mô-đun, cùng mã với server (`server/app/modules/`) và báo cáo (MOD-01…MOD-10):

```
mXX_<ten>/
├── models/        M – lớp dữ liệu (fromJson)
├── controllers/   C – gọi API, giữ trạng thái (ChangeNotifier)
└── views/         V – các trang *_page.dart và widget riêng của mô-đun
```

| Mô-đun | Người phụ trách | Đã chuyển |
|---|---|---|
| `m01_auth/` – Xác thực và tài khoản | TV1 @jfgafgfagfbja | ✅ `controllers/auth_controller.dart`, `controllers/auth_api.dart` (lớp `AuthApi`), `views/` (5 trang) |
| `m10_shell/` – Khung giao diện chung | TV1 @jfgafgfagfbja | ✅ `views/home_page.dart` (khung: `lib/core/`, `lib/widgets/`, `router.dart`, `app.dart`) |
| `m02_catalog/` – Danh mục, `m07_notifications/` – Thông báo, `m09_audit/` – Nhật ký | TV2 @nguyenthai9351-code | ✅ `views/`, `controllers/` (`catalog_api.dart`, `notifications_api.dart`, `audit_logs_api.dart`) |
| `m04_learners/` – Người học | TV3 @YNCoder205 | ✅ `views/`, `controllers/learners_api.dart` |
| `m05_faces/` – Khuôn mặt | TV3 @YNCoder205 | ✅ `views/`, `controllers/faces_api.dart` |
| `m06_attendance/` – Điểm danh | TV4 @vuong557 | ✅ `controllers/attendance_api.dart`, `views/` (phiên, quét camera, tự điểm danh, đơn xin phép, widget kết quả và ảnh bằng chứng) |
| `m03_training/` – Đào tạo, `m08_reports/` – Báo cáo | TV5 @dphu05 | ✅ `views/`, `controllers/` (`training_api.dart`, `report_api.dart`) |

Phân công chia lại ngày 26/11/2026. Danh sách tệp cụ thể của từng người: `docs/nhom/KE_HOACH_NHIEM_VU_MVC_CLOUD.md`
mục 3.3. Lớp dữ liệu hiện vẫn nằm chung trong
`lib/models/models.dart`; mỗi người tách phần của mình sang `models/` của mô-đun và `export` lại trong `models.dart`.
Chạy `flutter analyze` và `flutter test -j 1` (phải sạch) trước khi mở Pull Request.
