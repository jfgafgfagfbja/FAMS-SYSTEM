# MOD-02 - Danh muc

| Thong tin | Noi dung |
|---|---|
| Nguoi phu trach | TV2 - @nguyenthai9351-code |
| Pham vi | Don vi, can bo, dia diem va phong hoc |

## MVC

| Thanh phan | Vi tri |
|---|---|
| Model | `models.py`; repositories truy cap CSDL |
| View | `schemas.py` (unit/staff and location/room payloads); client `views/` |
| Controller | `controllers/*_controller.py`; client `controllers/catalog_api.dart` |
| Nghiep vu | `services/` |

## API

| Method | Duong dan | Chuc nang |
|---|---|---|
| GET, POST | `/api/v1/units` | Liet ke / tao don vi |
| PATCH, DELETE | `/api/v1/units/{unit_id}` | Cap nhat / xoa don vi |
| GET, POST | `/api/v1/staff` | Tim kiem / tao can bo |
| PATCH, DELETE | `/api/v1/staff/{staff_id}` | Cap nhat / xoa can bo |
| GET, POST | `/api/v1/locations` | Liet ke / tao dia diem |
| PATCH, DELETE | `/api/v1/locations/{location_id}` | Cap nhat / xoa dia diem |
| GET | `/api/v1/rooms`, `/api/v1/rooms/buildings` | Liet ke / loc phong va toa nha |
| POST | `/api/v1/rooms` | Tao phong hoc |
| PATCH, DELETE | `/api/v1/rooms/{room_id}` | Cap nhat / xoa phong hoc |

## Bang co so du lieu

`units`, `staff`, `locations`, `rooms`.

## Quy tac nghiep vu

- Vai tro can bo duoc suy ra tu loai don vi. Chi `ROLE_ADMIN` duoc ghi don vi va can bo; `ACADEMIC_MANAGERS` (Quan tri vien va Phong Dao tao) duoc ghi dia diem va phong.
- Phong dang duoc dung trong lich hoc khong the xoa; co the danh dau ngung su dung.
- Dia diem mac dinh duoc ap dung cho lich khong gan dia diem rieng. Toa do va ban kinh phong tuan theo gioi han xac thuc GPS.
