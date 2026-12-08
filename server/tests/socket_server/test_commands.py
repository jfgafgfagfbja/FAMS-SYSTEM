"""Kiem tra chung cho ca bang lenh: vai tro nao goi duoc lenh nao, lenh sua chi doi truong co gui.

Nghiep vu chi tiet cua tung lenh nam o cac test cu (tests/test_*.py, tests/mXX_*), da chay qua socket.
"""
import pytest

from app.core.security import hash_password
from app.db import models
from app.modules.m02_catalog.socket_controller import UnitUpdateData
from app.schemas import UnitUpdate
from app.socket_server.registry import COMMANDS, only
from tests.socket_client import ROUTES
from tools import sinh_bang_lenh

PUBLIC = {"KIEM_TRA_KET_NOI", "DANG_NHAP", "KHOI_PHUC_PHIEN", "LAM_MOI_PHIEN", "QUEN_MAT_KHAU",
          "DAT_LAI_MAT_KHAU"}
A, DT, CTSV = "admin", "training_office", "student_affairs"
VPK, LDK, BGH = "faculty_office", "faculty_leader", "board"
GV, SV, PH = "lecturer", "student", "parent"

# Chep tay tu ma tran quyen, KHONG suy ra tu code: sua quyen trong code ma quen o day thi test bao.
ROLES = {
    "DANH_SACH_DON_VI": {A, DT, CTSV, VPK, LDK, BGH, GV},
    "THEM_DON_VI SUA_DON_VI XOA_DON_VI": {A},
    "DANH_SACH_CAN_BO THEM_CAN_BO SUA_CAN_BO XOA_CAN_BO": {A},
    "DANH_SACH_DIA_DIEM DANH_SACH_PHONG DANH_SACH_TOA_NHA DANH_SACH_LOP": {A, DT, CTSV, VPK, LDK, GV},
    "THEM_DIA_DIEM SUA_DIA_DIEM XOA_DIA_DIEM THEM_PHONG SUA_PHONG XOA_PHONG": {A, DT},
    "DANH_SACH_GIANG_VIEN": {A, DT, VPK, LDK},
    "THEM_GIANG_VIEN SUA_GIANG_VIEN XOA_GIANG_VIEN": {A, DT},
    "LICH_DAY_HOM_NAY": {GV},
    "THEM_LOP SUA_LOP XOA_LOP": {A, DT, VPK},
    "GHI_DANH HUY_GHI_DANH THEM_LICH SUA_LICH XOA_LICH": {A, DT},
    "DANH_SACH_LICH": {A, DT, CTSV, VPK, LDK},
    "DANH_SACH_SINH_VIEN XEM_SINH_VIEN": {A, DT, CTSV, VPK, LDK, GV},
    "THEM_SINH_VIEN SUA_SINH_VIEN XOA_SINH_VIEN": {A, CTSV},
    "CHUYEN_CAN_SINH_VIEN": {A, DT, CTSV, VPK, LDK},
    "DANH_SACH_PHU_HUYNH DANH_SACH_CON": {A, DT, CTSV},
    "THEM_PHU_HUYNH SUA_PHU_HUYNH XOA_PHU_HUYNH LIEN_KET_CON BO_LIEN_KET_CON": {A, CTSV},
    "TUY_CHON_THONG_BAO SUA_TUY_CHON_THONG_BAO CON_CUA_TOI CHUYEN_CAN_CUA_CON": {PH},
    "KHUON_MAT_CUA_TOI XOA_KHUON_MAT_CUA_TOI XAC_NHAN_KET_QUA_KHUON_MAT": {SV},
    "KHUON_MAT_CHO_DUYET DUYET_KHUON_MAT TU_CHOI_KHUON_MAT": {CTSV},
    "MO_PHIEN NHAN_DIEN XAC_NHAN_TAY DONG_PHIEN": {A, GV},
    "DANH_SACH_PHIEN XEM_PHIEN DANH_SACH_LOP_PHIEN KET_QUA_PHIEN LICH_SU_SUA_KET_QUA":
        {A, DT, CTSV, VPK, LDK, GV},
    "SUA_KET_QUA": {A, GV, CTSV, LDK},
    "THONG_TIN_TU_DIEM_DANH TU_DIEM_DANH NOP_DON_XIN_PHEP XAC_NHAN_KET_QUA_DON": {SV},
    "DANH_SACH_DON_XIN_PHEP": {A, CTSV, LDK, GV, SV},
    "DUYET_DON TU_CHOI_DON": {GV, LDK},
    "TONG_QUAN": {A, DT, CTSV, VPK, LDK, BGH},
    "NHAT_KY_HE_THONG": {A, LDK},
}
EXPECTED = {name: roles for names, roles in ROLES.items() for name in names.split()}


def test_every_command_has_the_documented_roles():
    actual = {name: set(cmd.roles) for name, cmd in COMMANDS.items() if cmd.roles is not None}
    assert actual == EXPECTED
    assert {name for name, cmd in COMMANDS.items() if cmd.public} == PUBLIC


def test_every_business_command_is_reachable_from_the_old_tests():
    assert {name for _, _, name in ROUTES} | {"KIEM_TRA_KET_NOI", "KHOI_PHUC_PHIEN", "TAI_ANH"} == set(COMMANDS)


@pytest.fixture()
def accounts(db_session, seed):
    for role in (DT, CTSV, VPK, LDK, BGH, PH):
        db_session.add(models.User(email=f"{role}@test.local", password_hash=hash_password("mk123456"),
                                   role=role, full_name=role))
    db_session.commit()
    return {A: ("admin@test.local", "admin123"), GV: ("gv1@test.local", "gv123"),
            SV: ("sv1@test.local", "sv123"),
            **{r: (f"{r}@test.local", "mk123456") for r in (DT, CTSV, VPK, LDK, BGH, PH)}}


@pytest.mark.parametrize("role", [A, DT, CTSV, VPK, LDK, BGH, GV, SV, PH])
def test_server_refuses_commands_outside_the_role(role, accounts, connect):
    client = connect()
    client.login(*accounts[role])
    for name, roles in EXPECTED.items():
        if role not in roles:
            # Kiem tra quyen truoc khi doc du lieu: gui du lieu rong van phai bi tu choi vi quyen.
            assert client.error(name, {}) == "forbidden", name


def test_every_protected_command_needs_login(connect, seed):
    client = connect()
    for name in set(COMMANDS) - PUBLIC:
        assert client.error(name, {}) == "unauthorized", name


def test_only_keeps_unsent_fields_unsent():
    body = only(UnitUpdate, UnitUpdateData(unit_id=3, name="Khoa A"))
    assert type(body) is UnitUpdate
    assert body.model_dump(exclude_unset=True) == {"name": "Khoa A"}


def test_update_changes_only_sent_fields_and_null_clears(connect, seed, db_session):
    admin = connect()
    admin.login("admin@test.local", "admin123")
    place = admin.ok("THEM_DIA_DIEM", {"code": "CS1", "name": "Co so 1", "latitude": 16.0, "longitude": 108.2})
    room = admin.ok("THEM_PHONG", {"code": "A101", "name": "Phong A101", "location_id": place["id"],
                                   "building": "A", "capacity": 40})
    key = {"room_id": room["id"]}
    renamed = admin.ok("SUA_PHONG", {**key, "name": "Phong may"})
    assert (renamed["name"], renamed["building"], renamed["capacity"]) == ("Phong may", "A", 40)
    cleared = admin.ok("SUA_PHONG", {**key, "capacity": None})
    assert (cleared["name"], cleared["capacity"]) == ("Phong may", None)


def test_paged_list_reports_the_total(connect, seed):
    admin = connect()
    admin.login("admin@test.local", "admin123")
    text, _ = admin.send("DANH_SACH_SINH_VIEN", {"limit": 1})
    assert len(text["du_lieu"]) == 1 and text["tong_so"] == 2


def test_files_are_required_where_documented(connect, seed, db_session):
    sv = connect()
    sv.login("sv1@test.local", "sv123")
    assert sv.error("DANG_KY_KHUON_MAT", {"student_id": seed["sv1_id"]}) == "bad_request"
    assert sv.error("TU_DIEM_DANH", {"session_id": 1}) == "bad_request"


def test_delete_an_unused_faculty(connect, seed):
    admin = connect()
    admin.login("admin@test.local", "admin123")
    unit = admin.ok("THEM_DON_VI", {"code": "K-THU", "name": "Khoa Thu", "type": "faculty"})
    assert admin.ok("XOA_DON_VI", {"unit_id": unit["id"]}) == {"ok": True}
    [log] = admin.ok("NHAT_KY_HE_THONG", {"action": "unit.delete"})
    assert (log["target_id"], log["target_label"]) == (unit["id"], "K-THU - Khoa Thu")


def test_module_readmes_list_the_current_commands():
    """Sua lenh xong ma quen chay tools/sinh_bang_lenh.py thi test nay bao."""
    assert set(sinh_bang_lenh.MO_TA) == set(COMMANDS)
    for module in {c.handler.__module__.split(".")[2] for c in COMMANDS.values()}:
        path, current, expected = sinh_bang_lenh.updated(module)
        assert current == expected, path
