# Chuyển FAMS sang client – server bằng socket TCP

**Yêu cầu của thầy:** ứng dụng client – server độc lập (standalone). Server thể hiện địa chỉ IP và socket phục vụ, tiếp
nhận kết nối từ client, nhận gói tin (chuỗi hoặc tệp), xử lý rồi trả kết quả. **Không dùng HTTP/HTTPS, API, microservice.**

Nhánh làm việc: **`tv1/socket-tcp`**. TV1 đã làm xong khung và luồng chính. TV2–TV5 chuyển mô-đun của mình theo mục 4.

## 1. Kiến trúc

```
 CLIENT (Windows, Flutter)                             SERVER (Python)                       CSDL
 socket client 192.168.1.20:50123  ── gói tin TCP ──►  socket 192.168.1.10:9999 (LISTEN)
   views/        giao diện                              accept() → mỗi client một luồng
   controllers/  gửi lệnh            ◄── gói tin TCP ──  bảng lệnh → socket_controller (C)
                                                         → service (nghiệp vụ)
                                                         → repository, models (M)  ────────►  PostgreSQL
```

| Phía | Tệp | Việc |
|---|---|---|
| Server | `server/app/socket_server/server.py` | `socket() → bind() → listen() → accept()`; mỗi client một luồng `recv() → xử lý → sendall()` |
| Server | `server/app/socket_server/packet.py` | Định dạng gói tin, đọc đủ byte, kiểm tra kích thước |
| Server | `server/app/socket_server/registry.py` | Bảng lệnh: tên lệnh → hàm xử lý, quyền, kiểu dữ liệu |
| Server | `server/app/socket_server/window.py` | Cửa sổ server: IP, cổng, client đang kết nối, nhật ký gói tin |
| Client | `client/lib/core/packet.dart` | Cùng định dạng gói tin |
| Client | `client/lib/core/socket_client.dart` | Nối socket, gửi gói tin, ghép câu trả lời với yêu cầu |
| Client | `client/lib/core/api_client.dart` | `send()`, `sendPage()`, `sendForFile()`; tự nối lại và khôi phục đăng nhập khi rớt mạng |

## 2. Gói tin

TCP là dòng byte liên tục, một lần `recv()` có thể nhận nửa gói hoặc nhiều gói dính nhau. Vì vậy mỗi gói mở đầu bằng 12
byte ghi độ dài:

| `FAMS` | Độ dài chuỗi N | Độ dài tệp M | Chuỗi JSON (UTF-8) | Nội dung các tệp |
|---|---|---|---|---|
| 4 byte | 4 byte | 4 byte | N byte | M byte |

```
Client gửi:  {"ma": 4, "lenh": "NHAN_DIEN", "du_lieu": {"session_id": 3}, "tep": [{"ten": "frame.jpg", "kich_thuoc": 254256}]}
             + 254256 byte ảnh
Server trả:  {"ma": 4, "lenh": "NHAN_DIEN", "trang_thai": "OK", "du_lieu": [{"full_name": "...", "confidence": 0.96, ...}]}
Khi có lỗi:  {"ma": 5, "lenh": "DANG_NHAP", "trang_thai": "LOI", "ma_loi": "unauthorized", "thong_bao": "Sai email hoac mat khau"}
```

Đăng nhập gắn với **kết nối**: sau `DANG_NHAP`, mọi lệnh trên socket đó là của người vừa đăng nhập.

## 3. Chạy thử

| Bước | Làm gì |
|---|---|
| 1 | Mở Docker Desktop (chạy CSDL PostgreSQL) |
| 2 | Nhấp đúp `chay_server.bat`. Cửa sổ server hiện **IP** và **cổng 9999**. Lần đầu Windows hỏi tường lửa: chọn *Allow* để máy khác kết nối được |
| 3 | Nhấp đúp `chuan_bi_demo.bat`: tạo lớp `DEMO.SOCKET` có lịch học ngay bây giờ và chụp khuôn mặt gán cho `sv01`. Dùng tệp ảnh: `chuan_bi_demo.bat --anh D:\mat.jpg` |
| 4 | Nhấp đúp `chay_client.bat`. Client ở **máy khác**: bấm *Đổi máy chủ*, nhập `IP:cổng` hiện trên cửa sổ server |
| 5 | Đăng nhập `gv01@fams.edu.vn` / `gv123` → **Mở phiên** → quét webcam hoặc **Gửi ảnh từ tệp** → **Đóng phiên** |

Demo hai máy (đóng gói client, mở tường lửa, kịch bản, xử lý sự cố): [KICH_BAN_DEMO_LAN.md](KICH_BAN_DEMO_LAN.md).

**Cài đặt lần đầu (để lập trình):**

```bash
cd server && python -m venv venv && venv\Scripts\pip install -r requirements.txt && copy .env.example .env
venv\Scripts\python -m alembic upgrade head && venv\Scripts\python seed.py
cd ..\client && flutter pub get && flutter run -d windows
```

`flutter` báo *"Building with plugins requires symlink support"* thì bật Developer Mode của Windows, hoặc chạy
`powershell -ExecutionPolicy Bypass -File tool\chuan_bi_build_windows.ps1` rồi thêm `--no-pub` vào lệnh build / run.

## 4. Cách chuyển một mô-đun

Giao diện, nghiệp vụ (`service`), truy vấn (`repository`) và bảng CSDL **giữ nguyên**. Chỉ thay lớp giao tiếp.
Mẫu đầy đủ: `server/app/modules/m01_auth/socket_controller.py` và `server/app/modules/m06_attendance/socket_controller.py`.

**Bước 1 – Server.** Tạo `server/app/modules/mXX_<tên>/socket_controller.py`, mỗi lệnh một hàm. Ví dụ MOD-02:

```python
from app import schemas
from app.db.models import ROLE_ADMIN
from app.modules.m02_catalog.services import unit_service
from app.socket_server.registry import Context, command


class UnitUpdateData(schemas.UnitUpdate):      # khóa trước đây nằm trên đường dẫn giờ nằm trong dữ liệu
    unit_id: int


@command("SUA_DON_VI", roles=(ROLE_ADMIN,), data=UnitUpdateData, returns=schemas.UnitOut)
def update_unit(ctx: Context, data: UnitUpdateData):
    body = schemas.UnitUpdate(**data.model_dump(exclude={"unit_id"}, exclude_unset=True))
    return unit_service.update_unit(ctx.db, data.unit_id, body)
```

- `roles`, `data`, `returns` **chép đúng** từ controller cũ: `require_roles(...)`, kiểu của `body`, `response_model`.
- Danh sách phân trang: `return Reply(page.items, total=page.total)` (`Reply` cũng lấy từ `app.socket_server.registry`).
- Nhận tệp: `ctx.one_file()` hoặc `ctx.files`. Trả tệp: `return Reply(files=[ReceivedFile("bao_cao.xlsx", noi_dung)])`.
- Lỗi nghiệp vụ: service vẫn ném `AppError` như cũ, khung tự đổi thành gói tin lỗi.

**Bước 2.** Thêm một dòng `import` mô-đun vào `server/app/socket_server/commands.py`.

**Bước 3 – Client.** Trong lớp API của mô-đun, đổi lời gọi. Các trang không phải sửa.

| Cũ (HTTP) | Mới (socket) |
|---|---|
| `_c.patch('/units/$id', data: data)` | `_c.send('SUA_DON_VI', data: {'unit_id': id, ...?data})` |
| `_c.get('/units', query: query)` | `_c.send('DANH_SACH_DON_VI', data: ApiClient.withoutEmpty(query))` |
| `_c.getPage('/staff', query: query)` | `_c.sendPage('DANH_SACH_CAN_BO', data: query)` |
| `_c.postMultipart('/faces/enroll/$id', files: files)` | `_c.send('DANG_KY_KHUON_MAT', data: {'student_id': id}, files: files)` |
| `_c.getBytes('/reports/attendance/export', query: query)` | `_c.sendForFile('XUAT_EXCEL', data: ApiClient.withoutEmpty(query))` |

**Bước 4 – Test.** Thêm `server/tests/socket_server/test_mXX.py` theo mẫu `test_main_flow.py`: mỗi lệnh một ca đúng, một
ca sai quyền. Sửa các dòng của mình trong `client/test/api_layer_test.dart`. Chạy:

```bash
cd server && venv\Scripts\python -m pytest -q
cd client && flutter analyze && flutter test -j 1
```

**Bước 5 – Pull Request** vào nhánh **`tv1/socket-tcp`** (không phải `main`), từ tài khoản của chính mình.

Chức năng chưa chuyển vẫn mở được trang, nhưng báo *"Chức năng này chưa được chuyển sang kết nối socket"*. Tìm các chỗ còn lại:

```bash
git grep -nE "_c\.(get|getPage|post|patch|delete|postMultipart|getBytes)\(" -- client/lib
```

## 5. Bảng lệnh và người phụ trách

Dùng đúng tên dưới đây để client và server khớp nhau. ✅ = đã có.

### TV1 – MOD-01 Xác thực ✅

`KIEM_TRA_KET_NOI`, `DANG_NHAP`, `KHOI_PHUC_PHIEN`, `LAM_MOI_PHIEN`, `DANG_XUAT`, `THONG_TIN_TAI_KHOAN`, `DOI_MAT_KHAU`,
`QUEN_MAT_KHAU`, `DAT_LAI_MAT_KHAU`, `TAI_ANH`

### TV2 – MOD-02 Danh mục, MOD-07 Thông báo, MOD-09 Nhật ký (22 lệnh)

| Nhóm | Lệnh |
|---|---|
| Đơn vị | `DANH_SACH_DON_VI`, `THEM_DON_VI`, `SUA_DON_VI`, `XOA_DON_VI` |
| Cán bộ | `DANH_SACH_CAN_BO`, `THEM_CAN_BO`, `SUA_CAN_BO`, `XOA_CAN_BO` |
| Địa điểm | `DANH_SACH_DIA_DIEM`, `THEM_DIA_DIEM`, `SUA_DIA_DIEM`, `XOA_DIA_DIEM` |
| Phòng học | `DANH_SACH_PHONG`, `DANH_SACH_TOA_NHA`, `THEM_PHONG`, `SUA_PHONG`, `XOA_PHONG` |
| Thông báo | `DANH_SACH_THONG_BAO`, `SO_THONG_BAO_CHUA_DOC`, `DOC_THONG_BAO`, `DOC_TAT_CA_THONG_BAO` |
| Nhật ký | `NHAT_KY_HE_THONG` |

### TV3 – MOD-04 Người học, MOD-05 Khuôn mặt (29 lệnh)

| Nhóm | Lệnh |
|---|---|
| Sinh viên | `DANH_SACH_SINH_VIEN`, `XEM_SINH_VIEN`, `HO_SO_SINH_VIEN_CUA_TOI`, `THEM_SINH_VIEN`, `SUA_SINH_VIEN`, `XOA_SINH_VIEN` |
| Chuyên cần của SV | `CHUYEN_CAN_CUA_TOI`, `CHUYEN_CAN_SINH_VIEN` |
| Đồng ý sinh trắc | `NOI_DUNG_DONG_Y`, `DONG_Y_SINH_TRAC`, `RUT_DONG_Y` |
| Phụ huynh | `DANH_SACH_PHU_HUYNH`, `THEM_PHU_HUYNH`, `SUA_PHU_HUYNH`, `XOA_PHU_HUYNH`, `TUY_CHON_THONG_BAO`, `SUA_TUY_CHON_THONG_BAO` |
| Phụ huynh – con | `CON_CUA_TOI`, `CHUYEN_CAN_CUA_CON`, `DANH_SACH_CON`, `LIEN_KET_CON`, `BO_LIEN_KET_CON` |
| Khuôn mặt | `DANG_KY_KHUON_MAT` (tệp), `KHUON_MAT_CUA_TOI`, `XOA_KHUON_MAT_CUA_TOI`, `XAC_NHAN_KET_QUA_KHUON_MAT`, `KHUON_MAT_CHO_DUYET`, `DUYET_KHUON_MAT`, `TU_CHOI_KHUON_MAT` |

### TV4 – MOD-06 Điểm danh, đơn xin phép (17 lệnh, còn 10)

| Nhóm | Lệnh |
|---|---|
| Luồng chính ✅ | `MO_PHIEN`, `DANH_SACH_PHIEN`, `XEM_PHIEN`, `DANH_SACH_LOP_PHIEN`, `NHAN_DIEN` (tệp), `XAC_NHAN_TAY`, `DONG_PHIEN` |
| Còn lại của phiên | `THONG_TIN_TU_DIEM_DANH`, `TU_DIEM_DANH` (tệp), `KET_QUA_PHIEN`, `SUA_KET_QUA`, `LICH_SU_SUA_KET_QUA` |
| Đơn xin phép | `DANH_SACH_DON_XIN_PHEP`, `NOP_DON_XIN_PHEP`, `DUYET_DON`, `TU_CHOI_DON`, `XAC_NHAN_KET_QUA_DON` |

### TV5 – MOD-03 Đào tạo, MOD-08 Báo cáo (24 lệnh, còn 23)

| Nhóm | Lệnh |
|---|---|
| Giảng viên | `LICH_DAY_HOM_NAY` ✅, `DANH_SACH_GIANG_VIEN`, `THEM_GIANG_VIEN`, `SUA_GIANG_VIEN`, `XOA_GIANG_VIEN` |
| Lớp học phần | `DANH_SACH_LOP`, `XEM_LOP`, `THEM_LOP`, `SUA_LOP`, `XOA_LOP`, `SINH_VIEN_CUA_LOP`, `GHI_DANH`, `HUY_GHI_DANH` |
| Lịch học | `LICH_CUA_LOP`, `THEM_LICH`, `SUA_LICH`, `XOA_LICH`, `DANH_SACH_LICH`, `LICH_TUAN` |
| Báo cáo | `BAO_CAO_LOP`, `CANH_BAO_VANG`, `XUAT_EXCEL` (trả tệp), `TONG_QUAN`, `BAO_CAO_CUA_TOI` |

## 6. Việc cuối cùng (TV1, khi cả 5 người đã chuyển xong)

- Xóa phần HTTP: `server/app/api/`, `server/app/main.py`, `server/single_port.py`, các `*controller.py` và `endpoints/` cũ;
  `fastapi`, `uvicorn`, `slowapi`, `httpx` trong `requirements.txt`; `client/web/`, `client/nginx.conf`, `client/Dockerfile`.
- Xóa nhóm hàm *"chưa chuyển sang socket"* trong `api_client.dart`; đổi tên `ApiClient`, thư mục `lib/api/` cho khỏi nhầm với API web.
- Chuyển các test cũ còn gọi qua HTTP sang gọi qua socket.
- **Cách nộp:** nhóm chọn demo trực tiếp bằng hai máy trong cùng mạng LAN (08/12/2026), theo [KICH_BAN_DEMO_LAN.md](KICH_BAN_DEMO_LAN.md).
  Render chỉ nhận HTTP/HTTPS nên khi gộp nhánh này vào `main`, link cloud cũ sẽ ngừng hoạt động; chỉ gộp khi không còn cần link đó.

## 7. Đã kiểm tra

| Nội dung | Kết quả |
|---|---|
| Test server (36 ca mới đi qua socket TCP thật, 277 ca nghiệp vụ cũ) | 313/313 |
| Test client (có server TCP giả trong test: rớt mạng, nối lại, hết phiên, gói bị cắt / dính) | 58/58 |
| Luồng chính trên **ứng dụng Windows thật + server thật + mô hình nhận diện thật** (`client/integration_test/`) | Đạt |
| Tiến trình server không nạp thư viện web nào (`fastapi`, `uvicorn`, `starlette`, `http.server`…) | Có test tự động |
| Trình duyệt gọi vào cổng của server | Server đóng kết nối, không trả lời |
| Dừng rồi khởi động lại server khi client đang kết nối | Dùng lại được cổng ngay, client khôi phục đăng nhập |
| Gói `FAMS_Client.zip` giải nén ở chỗ khác, không có Flutter / Visual Studio | Chạy được |

Đã kết nối, đăng nhập và mở phiên từ client ở máy khác trong cùng mạng. Chưa thử xong: nhận diện bằng webcam trên client Windows.
Mật khẩu và ảnh đi trên mạng **chưa mã hóa**; chỉ nên chạy trong mạng LAN tin cậy.
