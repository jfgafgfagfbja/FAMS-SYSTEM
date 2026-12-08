# Kịch bản demo: server và client ở hai máy trong cùng mạng LAN

| Máy | Vai trò | Cần có |
|---|---|---|
| **Máy A** – server | Chạy server và CSDL, chiếu cửa sổ server | Docker Desktop, thư mục `FAMS-SYSTEM` đã cài (nhánh `tv1/socket-tcp`) |
| **Máy B** – client giảng viên | Đăng nhập, mở phiên, gửi ảnh, đóng phiên | Chỉ cần giải nén `FAMS_Client.zip`; nên có webcam |
| Máy C – client thứ hai (nếu có) | Cho thấy server phục vụ nhiều client cùng lúc | Như máy B |

## 1. Chuẩn bị trước buổi demo (tập thử ít nhất một lần)

**Máy A**

1. Nhấp đúp `dong_goi_client.bat`, chép `FAMS_Client.zip` sang máy B (USB, Drive…).
2. Nhấp chuột phải `mo_tuong_lua.bat` → **Run as administrator**. Tệp này chỉ mở cổng 9999 cho các máy cùng mạng.
3. Mở Docker Desktop, rồi nhấp đúp `chay_server.bat`. Ghi lại **địa chỉ IP** trên cửa sổ server, ví dụ `192.168.1.96`.
4. Nhấp đúp `chuan_bi_demo.bat`, chụp khuôn mặt **một thành viên** (bạn này sẽ đứng trước camera khi demo). Trong hệ thống bạn
   đó là sinh viên mẫu `SV0001`.

**Máy B**

5. Nối cùng Wi-Fi với máy A. Giải nén, chạy `fams_client.exe`. Windows báo *"Windows protected your PC"* thì chọn
   *More info → Run anyway*, vì ứng dụng của nhóm chưa có chữ ký số.
6. Bấm **Đổi máy chủ**, nhập `IP:9999` của máy A. Hiện **Đã kết nối** là được.
7. Đi hết mục 3 một lần. Trước buổi thật, chạy lại `chuan_bi_demo.bat` để có buổi học mới (mỗi buổi học chỉ mở phiên được một lần,
   lịch demo kéo dài 2 giờ).

## 2. Trình bày (theo đúng thứ tự thầy yêu cầu)

| Phần | Nội dung | Người nói |
|---|---|---|
| 1. Các phân hệ | 10 phân hệ, 9 nhóm người dùng (báo cáo mục 1) | TV1 |
| 2. Các chức năng | Mỗi người nói chức năng của phân hệ mình phụ trách (mục 2) | TV1 → TV5 |
| 3. Các mô-đun | Mô-đun truyền thông socket và gói tin (TV1), rồi mô-đun của từng người theo MVC (mục 3) | TV1 → TV5 |
| 4. Thao tác luồng chính | Chạy thật trên hai máy, theo bảng dưới (mục 4) | TV1 ở máy A, TV4 ở máy B |

## 3. Thao tác luồng chính

| # | Máy | Làm | Chỉ cho thầy thấy |
|---|---|---|---|
| 1 | A | Mở cửa sổ server | **Địa chỉ IP**, **Socket TCP IP:9999 (LISTEN)**, chưa có client nào |
| 2 | B | Mở client, **Đổi máy chủ** → nhập IP của A | Client: `TCP IP-B:cổng → IP-A:9999`. Server: nhật ký hiện *tiếp nhận kết nối – accept()*, bảng trên có một dòng client mới, đúng IP của máy B |
| 3 | B | Đăng nhập `gv01@fams.edu.vn` / `gv123` | Nhật ký server có gói `DANG_NHAP`; bấm vào dòng đó, mật khẩu được che |
| 4 | B | Bấm **Mở phiên** ở lớp `DEMO.SOCKET` | Gói `MO_PHIEN`: client gửi chuỗi, server trả mã phiên |
| 5 | B | Bạn đã chụp khuôn mặt đứng trước webcam, hoặc **Gửi ảnh từ tệp** | Gói `NHAN_DIEN` có **tệp** kèm theo (cột Tệp ghi số KB). Server trả họ tên, độ khớp; client vẽ khung quanh mặt |
| 6 | B | Bấm **Đóng phiên** | Server trả số có mặt, số vắng; sinh viên chưa điểm danh thành *Vắng* |
| 7 | C | Đăng nhập cùng lúc | Server có hai client, mỗi client một luồng và một tài khoản |
| 8 | A | Bấm **Dừng server**, rồi **Khởi động** | Client báo mất kết nối; thao tác tiếp theo tự nối lại, không phải đăng nhập lại |

**Chứng minh không dùng web:** trên máy A, gõ lệnh sau để thấy đúng socket đang `LISTENING` và `ESTABLISHED`. Mở
`http://IP:9999` bằng trình duyệt thì không có gì hiện ra, và nhật ký server ghi *gói tin không phải của FAMS*.

```powershell
netstat -ano | findstr :9999
```

## 4. Câu hỏi thầy có thể hỏi

| Câu hỏi | Trả lời |
|---|---|
| Vì sao dùng TCP, không dùng UDP? | Điểm danh và ảnh phải đến đủ, đúng thứ tự. TCP bảo đảm việc đó; UDP có thể mất gói |
| Nhiều client cùng lúc thì sao? | `accept()` trả về một socket riêng cho mỗi client, server tạo một luồng riêng để phục vụ |
| Làm sao biết một gói tin dài bao nhiêu? | 12 byte đầu ghi độ dài chuỗi và độ dài tệp. Server gọi `recv()` đến khi đủ số byte đó |
| Server biết ai đang gửi lệnh bằng cách nào? | Đăng nhập gắn với kết nối. Mỗi lệnh server kiểm tra lại quyền của người đang đăng nhập trên socket đó |
| MVC nằm ở đâu? | Server: model, repository (M), `socket_controller` (C). Client: views (V), controllers, models. Nghiệp vụ tách riêng ở service |
| Dữ liệu có mã hóa không? | Mật khẩu lưu trong CSDL đã băm. Đường truyền chưa mã hóa nên nhóm chạy trong mạng LAN; hướng phát triển là thêm TLS cho socket |

## 5. Khi có sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| Client báo *Không kết nối được máy chủ* | Trên máy B chạy lệnh kiểm tra ở dưới. `TcpTestSucceeded : False` thì lỗi ở mạng hoặc tường lửa, không phải do FAMS |
| Đã mở tường lửa vẫn không vào được | Có thể trước đó đã bấm *Cancel* khi Windows hỏi, tạo quy tắc **chặn** `python.exe`. Vào *Windows Defender Firewall → Allow an app*, cho phép Python ở cả Private và Public |
| Hai máy cùng Wi-Fi trường nhưng không thấy nhau | Wi-Fi công cộng thường chặn các máy liên lạc với nhau. Dùng **điểm phát sóng của điện thoại** cho cả hai máy, rồi nhập lại IP mới |
| IP trên cửa sổ server không dùng được | Máy có nhiều card mạng (VPN, Docker). Tắt VPN rồi khởi động lại server, hoặc dùng địa chỉ *IPv4* của Wi-Fi trong lệnh `ipconfig` |
| Không có nút *Mở phiên* | Buổi demo cũ đã dùng hoặc quá 2 giờ: chạy lại `chuan_bi_demo.bat`, rồi kéo để tải lại trang chủ |
| Không nhận ra ai, khung luôn ghi người lạ | Chưa đăng ký khuôn mặt. Trên máy A chạy lại `chuan_bi_demo.bat`; dòng cuối phải ghi *Khuon mat server nhan dien duoc luc nay* từ 1 trở lên. Không cần khởi động lại server hay mở phiên mới |
| Webcam không lên | Đóng ứng dụng khác đang dùng camera (Zoom, Teams), hoặc dùng **Gửi ảnh từ tệp** |
| Không mang được máy thứ hai | Chạy cả server và client trên một máy, nhập `127.0.0.1:9999` |

```powershell
Test-NetConnection 192.168.1.96 -Port 9999
```

**Sau buổi demo:** mở cửa sổ lệnh quyền admin, chạy `mo_tuong_lua.bat xoa` để đóng cổng.

**Chỉ thao tác trong luồng chính** cho tới khi TV2–TV5 chuyển xong mô-đun. Trang chưa chuyển sẽ báo *"Chức năng này chưa được
chuyển sang kết nối socket"*.

## 6. Build lại client (khi có thay đổi)

```bash
cd client
flutter pub get
powershell -ExecutionPolicy Bypass -File tool\chuan_bi_build_windows.ps1
flutter build windows --release --no-pub
```

Sau đó chạy lại `dong_goi_client.bat`.
