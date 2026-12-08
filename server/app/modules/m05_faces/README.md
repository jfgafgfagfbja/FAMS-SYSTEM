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
| `socket_controller.py` | Controller: nhận lệnh và tệp ảnh từ client qua socket |

Client đặt tại `client/lib/modules/m05_faces/`: `views/` chứa trang đăng ký, camera và duyệt khuôn mặt; `controllers/faces_api.dart` chứa `FacesApi`.

## Lệnh socket (7)

Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; dấu `?` là trường không bắt buộc.

| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |
|---|---|---|---|
| `DANG_KY_KHUON_MAT` | Đăng ký ảnh khuôn mặt, chờ duyệt | `student_id`, **1 hoặc nhiều ảnh** | Mọi tài khoản |
| `KHUON_MAT_CUA_TOI` | Trạng thái các ảnh đã đăng ký | – | Sinh viên |
| `XOA_KHUON_MAT_CUA_TOI` | Xóa toàn bộ dữ liệu khuôn mặt của mình | – | Sinh viên |
| `XAC_NHAN_KET_QUA_KHUON_MAT` | Xác nhận đã nhận kết quả duyệt | `embedding_id` | Sinh viên |
| `KHUON_MAT_CHO_DUYET` | Ảnh chờ duyệt, kèm cảnh báo trùng | – | P. CTSV |
| `DUYET_KHUON_MAT` | Duyệt ảnh | `embedding_id` | P. CTSV |
| `TU_CHOI_KHUON_MAT` | Từ chối ảnh, bắt buộc lý do | `embedding_id`, `reason` | P. CTSV |

## CSDL

`face_embeddings`; embedding vector 512 chiều với chỉ mục HNSW cosine.

## Quy tắc nghiệp vụ

- Chỉ sinh viên đã consent mới được đăng ký hoặc nhận diện.
- Embedding mới mặc định `pending`; chỉ `approved` mới dùng nhận diện.
- Chỉ P.CTSV được duyệt/từ chối; từ chối bắt buộc có lý do.
- `FACE_MODEL=buffalo_l` cho máy dev và `FACE_MODEL=buffalo_s` cho cloud 512 MB. Đổi mô hình thì mọi khuôn mặt phải **đăng ký lại**: vector của hai mô hình không so sánh được với nhau.
- Tải model InsightFace trong build Docker/Render; ảnh pending lưu tạm và xóa sau quyết định.
