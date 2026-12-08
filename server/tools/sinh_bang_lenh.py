"""Sinh bang lenh socket trong README cua tung mo-dun, lay tu chinh bang lenh cua server.

    python tools/sinh_bang_lenh.py            ghi lai README
    python tools/sinh_bang_lenh.py --kiem     chi kiem tra README con khop voi code khong (dung trong test)

Them lenh moi: khai bao @command o socket_controller.py, them mo ta vao MO_TA roi chay lai.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.socket_server import commands  # noqa: E402,F401
from app.socket_server.registry import COMMANDS  # noqa: E402

MODULES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "modules")

VAI_TRO = {"admin": "Quản trị viên", "training_office": "P. Đào tạo", "student_affairs": "P. CTSV",
           "faculty_office": "VP Khoa", "faculty_leader": "Lãnh đạo Khoa", "board": "Ban ngành",
           "lecturer": "Giảng viên", "student": "Sinh viên", "parent": "Phụ huynh"}

# Lenh gui kem tep / tra ve tep.
GUI_TEP = {"NHAN_DIEN": "1 ảnh", "TU_DIEM_DANH": "1 ảnh", "DANG_KY_KHUON_MAT": "1 hoặc nhiều ảnh"}
TRA_TEP = {"TAI_ANH": "tệp ảnh", "XUAT_EXCEL": "tệp Excel"}

MO_TA = {
    "KIEM_TRA_KET_NOI": "Kiểm tra server còn phục vụ",
    "DANG_NHAP": "Đăng nhập, gắn kết nối với người dùng",
    "KHOI_PHUC_PHIEN": "Đăng nhập lại bằng token sau khi rớt mạng",
    "LAM_MOI_PHIEN": "Đổi token hết hạn lấy token mới",
    "DANG_XUAT": "Đăng xuất, thu hồi token",
    "THONG_TIN_TAI_KHOAN": "Thông tin tài khoản đang đăng nhập",
    "DOI_MAT_KHAU": "Đổi mật khẩu, đăng xuất các phiên khác",
    "QUEN_MAT_KHAU": "Gửi mã OTP qua email",
    "DAT_LAI_MAT_KHAU": "Đặt lại mật khẩu bằng OTP",
    "TAI_ANH": "Tải ảnh bằng chứng (đường dẫn có chữ ký)",
    "DANH_SACH_DON_VI": "Danh sách đơn vị", "THEM_DON_VI": "Thêm đơn vị",
    "SUA_DON_VI": "Sửa mã, tên đơn vị", "XOA_DON_VI": "Xóa đơn vị chưa dùng",
    "DANH_SACH_CAN_BO": "Tìm cán bộ", "THEM_CAN_BO": "Thêm tài khoản cán bộ",
    "SUA_CAN_BO": "Sửa hồ sơ cán bộ", "XOA_CAN_BO": "Xóa cán bộ",
    "DANH_SACH_DIA_DIEM": "Danh sách địa điểm điểm danh", "THEM_DIA_DIEM": "Thêm địa điểm",
    "SUA_DIA_DIEM": "Sửa địa điểm, tọa độ, bán kính", "XOA_DIA_DIEM": "Xóa địa điểm",
    "DANH_SACH_PHONG": "Tìm phòng học", "DANH_SACH_TOA_NHA": "Danh sách tòa nhà",
    "THEM_PHONG": "Thêm phòng học", "SUA_PHONG": "Sửa phòng học", "XOA_PHONG": "Xóa phòng chưa xếp lịch",
    "LICH_DAY_HOM_NAY": "Lịch dạy hôm nay của giảng viên",
    "DANH_SACH_GIANG_VIEN": "Tìm giảng viên", "THEM_GIANG_VIEN": "Thêm giảng viên",
    "SUA_GIANG_VIEN": "Sửa hồ sơ giảng viên", "XOA_GIANG_VIEN": "Xóa giảng viên",
    "DANH_SACH_LOP": "Tìm lớp học phần trong phạm vi được xem", "XEM_LOP": "Chi tiết lớp học phần",
    "THEM_LOP": "Thêm lớp học phần", "SUA_LOP": "Sửa lớp học phần", "XOA_LOP": "Xóa lớp học phần",
    "SINH_VIEN_CUA_LOP": "Sinh viên của lớp", "GHI_DANH": "Ghi danh sinh viên vào lớp",
    "HUY_GHI_DANH": "Hủy ghi danh", "LICH_CUA_LOP": "Lịch học của lớp",
    "THEM_LICH": "Xếp lịch học", "SUA_LICH": "Sửa lịch học", "XOA_LICH": "Xóa lịch học",
    "DANH_SACH_LICH": "Tìm lịch học toàn trường", "LICH_TUAN": "Lịch học, lịch dạy theo tuần",
    "DANH_SACH_SINH_VIEN": "Tìm sinh viên trong phạm vi được xem", "XEM_SINH_VIEN": "Hồ sơ một sinh viên",
    "HO_SO_SINH_VIEN_CUA_TOI": "Hồ sơ sinh viên của chính mình", "THEM_SINH_VIEN": "Thêm sinh viên",
    "SUA_SINH_VIEN": "Sửa hồ sơ sinh viên", "XOA_SINH_VIEN": "Xóa sinh viên",
    "CHUYEN_CAN_CUA_TOI": "Chuyên cần chi tiết từng buổi của chính mình",
    "CHUYEN_CAN_SINH_VIEN": "Chuyên cần chi tiết của một sinh viên",
    "NOI_DUNG_DONG_Y": "Nội dung phiếu đồng ý dùng dữ liệu khuôn mặt",
    "DONG_Y_SINH_TRAC": "Ghi nhận đồng ý (tự xác nhận hoặc bản giấy)",
    "RUT_DONG_Y": "Rút đồng ý, xóa dữ liệu khuôn mặt",
    "DANH_SACH_PHU_HUYNH": "Tìm phụ huynh", "THEM_PHU_HUYNH": "Thêm tài khoản phụ huynh",
    "SUA_PHU_HUYNH": "Sửa hồ sơ phụ huynh", "XOA_PHU_HUYNH": "Xóa phụ huynh",
    "DANH_SACH_CON": "Các con đã liên kết với phụ huynh", "LIEN_KET_CON": "Liên kết phụ huynh với sinh viên",
    "BO_LIEN_KET_CON": "Bỏ liên kết", "TUY_CHON_THONG_BAO": "Xem tùy chọn nhận thông báo",
    "SUA_TUY_CHON_THONG_BAO": "Đổi tùy chọn nhận thông báo", "CON_CUA_TOI": "Danh sách con của phụ huynh",
    "CHUYEN_CAN_CUA_CON": "Chuyên cần của con",
    "DANG_KY_KHUON_MAT": "Đăng ký ảnh khuôn mặt, chờ duyệt",
    "KHUON_MAT_CUA_TOI": "Trạng thái các ảnh đã đăng ký",
    "XOA_KHUON_MAT_CUA_TOI": "Xóa toàn bộ dữ liệu khuôn mặt của mình",
    "XAC_NHAN_KET_QUA_KHUON_MAT": "Xác nhận đã nhận kết quả duyệt",
    "KHUON_MAT_CHO_DUYET": "Ảnh chờ duyệt, kèm cảnh báo trùng", "DUYET_KHUON_MAT": "Duyệt ảnh",
    "TU_CHOI_KHUON_MAT": "Từ chối ảnh, bắt buộc lý do",
    "MO_PHIEN": "Mở phiên điểm danh", "DANH_SACH_PHIEN": "Danh sách phiên", "XEM_PHIEN": "Chi tiết phiên",
    "DANH_SACH_LOP_PHIEN": "Danh sách lớp kèm trạng thái điểm danh",
    "NHAN_DIEN": "Nhận diện khuôn mặt trong ảnh lớp học, ghi điểm danh",
    "XAC_NHAN_TAY": "Giảng viên xác nhận tay", "DONG_PHIEN": "Đóng phiên, ghi vắng, tổng kết",
    "THONG_TIN_TU_DIEM_DANH": "Phòng học của buổi trước khi tự điểm danh",
    "TU_DIEM_DANH": "Sinh viên tự điểm danh bằng ảnh và vị trí",
    "KET_QUA_PHIEN": "Kết quả điểm danh của phiên", "SUA_KET_QUA": "Sửa kết quả, bắt buộc lý do",
    "LICH_SU_SUA_KET_QUA": "Lịch sử sửa một kết quả",
    "DANH_SACH_DON_XIN_PHEP": "Đơn xin phép trong phạm vi được xem", "NOP_DON_XIN_PHEP": "Nộp đơn xin phép vắng",
    "DUYET_DON": "Duyệt đơn", "TU_CHOI_DON": "Từ chối đơn, bắt buộc lý do",
    "XAC_NHAN_KET_QUA_DON": "Xác nhận đã nhận kết quả duyệt đơn",
    "DANH_SACH_THONG_BAO": "Hộp thư thông báo của mình", "SO_THONG_BAO_CHUA_DOC": "Số thông báo chưa đọc",
    "DOC_THONG_BAO": "Đánh dấu đã đọc một thông báo", "DOC_TAT_CA_THONG_BAO": "Đánh dấu đã đọc tất cả",
    "BAO_CAO_LOP": "Tỉ lệ vắng của từng sinh viên trong lớp", "CANH_BAO_VANG": "Sinh viên vượt ngưỡng vắng",
    "XUAT_EXCEL": "Xuất bảng điểm danh", "TONG_QUAN": "Thống kê theo học kỳ, theo Khoa",
    "BAO_CAO_CUA_TOI": "Tóm tắt chuyên cần theo lớp của mình",
    "NHAT_KY_HE_THONG": "Tìm, lọc nhật ký thao tác",
}


def _roles(cmd) -> str:
    if cmd.public:
        return "Chưa cần đăng nhập"
    if cmd.roles is None:
        return "Mọi tài khoản"
    return ", ".join(VAI_TRO[r] for r in cmd.roles)


def _fields(cmd) -> str:
    schema = cmd.data.json_schema() if cmd.data else {}
    required = schema.get("required", [])
    names = [f"`{n}`" if n in required else f"`{n}`?" for n in schema.get("properties", {})]
    if cmd.name in GUI_TEP:
        names.append(f"**{GUI_TEP[cmd.name]}**")
    return ", ".join(names) or "–"


def section(module: str, number: str) -> str:
    """Muc "Lenh socket" cua mot mo-dun."""
    mine = [c for c in COMMANDS.values() if c.handler.__module__ == f"app.modules.{module}.socket_controller"]
    rows = []
    for c in mine:
        note = f" → trả **{TRA_TEP[c.name]}**" if c.name in TRA_TEP else ""
        rows.append(f"| `{c.name}` | {MO_TA[c.name]}{note} | {_fields(c)} | {_roles(c)} |")
    return (f"## {number}Lệnh socket ({len(mine)})\n\n"
            "Controller nhận lệnh: `socket_controller.py`. Bảng này sinh từ code bằng `tools/sinh_bang_lenh.py`; "
            "dấu `?` là trường không bắt buộc.\n\n"
            "| Lệnh | Chức năng | Dữ liệu gửi | Ai gọi được |\n|---|---|---|---|\n" + "\n".join(rows) + "\n\n")


_HEADING = re.compile(r"^## (\d+\. )?[^\n]*(?:API|Lệnh socket)[^\n]*\n.*?(?=^---$|^## |\Z)", re.M | re.S)


def updated(module: str) -> tuple[str, str, str]:
    """(duong dan README, noi dung hien tai, noi dung dung voi code)"""
    path = os.path.join(MODULES, module, "README.md")
    with open(path, encoding="utf-8") as f:
        current = f.read()
    assert _HEADING.search(current), f"{path}: khong co muc API / Lenh socket"
    return path, current, _HEADING.sub(lambda m: section(module, m[1] or ""), current, count=1)


def main() -> int:
    assert set(MO_TA) == set(COMMANDS), set(MO_TA) ^ set(COMMANDS)
    modules = sorted({c.handler.__module__.split(".")[2] for c in COMMANDS.values()})
    stale = []
    for module in modules:
        path, current, new = updated(module)
        if current != new:
            stale.append(module)
            if "--kiem" not in sys.argv:
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new)
    print("Da cap nhat:" if "--kiem" not in sys.argv else "Chua khop voi code:", ", ".join(stale) or "khong co")
    return 1 if stale and "--kiem" in sys.argv else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
