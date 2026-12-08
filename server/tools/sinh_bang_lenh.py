"""Sinh bang lenh socket trong README cua tung mo-dun, lay tu chinh bang lenh cua server.

    python tools/sinh_bang_lenh.py            ghi lai README
    python tools/sinh_bang_lenh.py --kiem     chi kiem tra README con khop voi code khong (dung trong test)

Them lenh moi: khai bao @command o socket_controller.py, them mo ta vao
app/socket_server/labels.py roi chay lai.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.socket_server import commands  # noqa: E402,F401
from app.socket_server.labels import MO_TA, VAI_TRO  # noqa: E402
from app.socket_server.registry import COMMANDS  # noqa: E402

MODULES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "modules")

# Lenh gui kem tep / tra ve tep.
GUI_TEP = {"NHAN_DIEN": "1 ảnh", "TU_DIEM_DANH": "1 ảnh", "DANG_KY_KHUON_MAT": "1 hoặc nhiều ảnh"}
TRA_TEP = {"TAI_ANH": "tệp ảnh", "XUAT_EXCEL": "tệp Excel"}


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
