# MOD-04 - Người học

| Mục | Nội dung |
|---|---|
| Người phụ trách | TV3 - GitHub [@YNCoder205](https://github.com/YNCoder205) |
| Phạm vi | Hồ sơ sinh viên, phụ huynh, liên kết cha/mẹ-con, đồng ý sử dụng dữ liệu khuôn mặt |
| Chức năng | Quản lý sinh viên/phụ huynh, phân trang và tra cứu, consent sinh trắc |

## MVC

| Tệp | Vai trò |
|---|---|
| `models.py` | `Student`, `Parent`, `ParentStudent` |
| `repositories/` | Truy vấn hồ sơ, liên kết và danh sách |
| `schemas/` | Schema JSON sinh viên và phụ huynh |
| `services/` | Nghiệp vụ hồ sơ, consent, liên kết và mapper `Student` |
| `api/v1/endpoints/` | Controller `/api/v1/students` và `/api/v1/parents` |

Client đặt tại `client/lib/modules/m04_learners/`: `views/` chứa trang sinh viên, phụ huynh, con và form consent; `controllers/learners_api.dart` chứa `StudentsApi`, `ParentsApi`.

## API

| Method | Đường dẫn |
|---|---|
| GET/POST/PATCH/DELETE | `/api/v1/students` và `/api/v1/students/{id}` |
| GET | `/api/v1/students/me`, `/api/v1/students/consent-policy` |
| POST | `/api/v1/students/{id}/consent`, `/api/v1/students/{id}/consent/withdraw` |
| GET/POST/PATCH/DELETE | `/api/v1/parents` và `/api/v1/parents/{id}` |
| GET/PATCH | `/api/v1/parents/me/preferences`, `/api/v1/parents/me/children` |

## CSDL

`students`, `parents`, `parent_students`.

## Quy tắc nghiệp vụ

- Sinh viên/nhân viên ghi consent theo phiên bản hiện hành.
- Chỉ sinh viên tự consent cho chính mình; nhân viên chỉ nhập consent bản giấy.
- Rút consent xóa toàn bộ embedding khuôn mặt của sinh viên.
- Liên kết phụ huynh-sinh viên không trùng lặp.
