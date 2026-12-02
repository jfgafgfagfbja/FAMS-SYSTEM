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
| Controller | `controllers/notifications_controller.py`; client `controllers/notifications_api.dart` |
| Nghiep vu | `services/` |

## API

| Method | Duong dan | Chuc nang |
|---|---|---|
| GET | `/api/v1/notifications` | Hop thu cua nguoi dung dang nhap |
| GET | `/api/v1/notifications/unread-count` | So thong bao chua doc |
| POST | `/api/v1/notifications/read-all` | Danh dau da doc tat ca |
| POST | `/api/v1/notifications/{notification_id}/read` | Danh dau da doc mot muc |

## Bang co so du lieu

`notifications` - hop thu app va hang doi email; co rang buoc duy nhat theo nguoi dung, ban ghi diem danh va loai su kien.

## Quy tac nghiep vu va email tren Render

- Moi nguoi dung chi doc/danh dau thong bao cua chinh minh.
- Tao thong bao khong phu thuoc SMTP; email gui bat dong bo va co the thu lai.
- Khi khong cau hinh `SMTP_HOST`, chi gui thong bao trong ung dung (OTP hien thi o log dev); demo co the de trong.
- De bat email tren Render, khai bao `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, va `MAIL_FROM`. Khong commit gia tri bi mat; Gmail can dung app password.
