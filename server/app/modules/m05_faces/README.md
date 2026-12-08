# MOD-05 - Khuôn mặt

| Mục | Nội dung |
|---|---|
| Người phụ trách | TV3 - GitHub [@YNCoder205](https://github.com/YNCoder205) |
| Phạm vi | Đăng ký, kiểm tra chất lượng/liveness, duyệt/từ chối, xóa dữ liệu khuôn mặt |
| Chức năng | InsightFace, embedding 512 chiều, quy trình P.CTSV duyệt |

## MVC

| Tệp | Vai trò |
|---|---|
| `models.py` | `FaceEmbedding` |
| `repositories/` | Truy vấn embedding, pending, đối chiếu trùng |
| `schemas/` | Schema đăng ký, kết quả duyệt và dữ liệu của sinh viên |
| `services/` | Nhận diện, lưu embedding, liveness, quy trình duyệt |
| `api/v1/endpoints/faces.py` | Controller `/api/v1/faces` |

Client đặt tại `client/lib/modules/m05_faces/`: `views/` chứa trang đăng ký, camera và duyệt khuôn mặt; `controllers/faces_api.dart` chứa `FacesApi`.

## API

| Method | Đường dẫn |
|---|---|
| POST | `/api/v1/faces/enroll/{student_id}` |
| GET/DELETE | `/api/v1/faces/mine` |
| POST | `/api/v1/faces/mine/{id}/acknowledge` |
| GET | `/api/v1/faces/pending` |
| PATCH | `/api/v1/faces/{id}/approve` |
| PATCH | `/api/v1/faces/{id}/reject` |

## CSDL

`face_embeddings`; embedding vector 512 chiều với chỉ mục HNSW cosine.

## Quy tắc nghiệp vụ

- Chỉ sinh viên đã consent mới được đăng ký hoặc nhận diện.
- Embedding mới mặc định `pending`; chỉ `approved` mới dùng nhận diện.
- Chỉ P.CTSV được duyệt/từ chối; từ chối bắt buộc có lý do.
- `FACE_MODEL=buffalo_l` cho máy dev và `FACE_MODEL=buffalo_s` cho cloud 512 MB.
- Tải model InsightFace trong build Docker/Render; ảnh pending lưu tạm và xóa sau quyết định.
