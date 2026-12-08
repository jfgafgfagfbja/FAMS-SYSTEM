# MOD-07 - Thong bao

| Thong tin | Noi dung |
|---|---|
| Nguoi phu trach | TV2 - @nguyenthai9351-code |
| Pham vi | Hop thu trong ung dung va hang doi email thong bao |

## MVC

| Thanh phan | Vi tri |
|---|---|
| Model | `models.py`; `repositories/` |
| View | `schemas.py`; client `views/` |
| Controller | `socket_controller.py`; client `controllers/notifications_api.dart` |
| Nghiep vu | `services/` |

## Lệnh socket (4)

Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; dấu `?` là trường không bắt buộc.

| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |
|---|---|---|---|
| `DANH_SACH_THONG_BAO` | Hộp thư thông báo của mình | `unread_only`?, `limit`? | Mọi tài khoản |
| `SO_THONG_BAO_CHUA_DOC` | Số thông báo chưa đọc | – | Mọi tài khoản |
| `DOC_THONG_BAO` | Đánh dấu đã đọc một thông báo | `notification_id` | Mọi tài khoản |
| `DOC_TAT_CA_THONG_BAO` | Đánh dấu đã đọc tất cả | – | Mọi tài khoản |

## Bang co so du lieu

`notifications` - hop thu app va hang doi email; co rang buoc duy nhat theo nguoi dung, ban ghi diem danh va loai su kien.

## Quy tac nghiep vu va email tren Render

- Moi nguoi dung chi doc/danh dau thong bao cua chinh minh.
- Tao thong bao khong phu thuoc SMTP; email gui bat dong bo va co the thu lai.
- Khi khong cau hinh `SMTP_HOST`, chi gui thong bao trong ung dung (OTP hien thi o log dev); demo co the de trong.
- De bat email tren Render, khai bao `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, va `MAIL_FROM`. Khong commit gia tri bi mat; Gmail can dung app password.
