# camera_windows 0.2.6+5, bản sửa cho FAMS

Chép nguyên từ pub.dev (`camera_windows` 0.2.6+5, giấy phép BSD trong `LICENSE`). Chỉ sửa một chỗ:
`windows/camera_plugin.cpp` lưu ảnh và video tạm vào thư mục **Temp** của người dùng thay vì **Pictures** và **Videos**.

**Lý do.** Máy bật Windows Defender → *Truy cập thư mục được kiểm soát* (chống ransomware) chặn
ứng dụng lạ ghi vào `Pictures`. Khi đó `takePicture()` báo
`CameraException(system_error, Failed to get capture path for picture)`.

Nhật ký *Microsoft-Windows-Windows Defender/Operational* ghi sự kiện 1123 cho `fams_client.exe`.
Client đọc ảnh xong là xóa (`lib/modules/m05_faces/views/camera_capture.dart`), nên lưu ở Temp là đủ.
Cách này cũng tránh để lại ảnh khuôn mặt trong thư mục ảnh của người dùng.

Khi nâng cấp `camera_windows`: chép bản mới vào đây rồi sửa lại hàm `GetCaptureFolder`.
