"""MOD-02 Danh muc - lenh socket: don vi, can bo, dia diem diem danh, phong hoc."""
from pydantic import BaseModel

from app import schemas
from app.core.authz import ACADEMIC_MANAGERS, CLASS_VIEWERS
from app.db.models import (FACULTY_ROLES, ROLE_ADMIN, ROLE_AFFAIRS, ROLE_BOARD, ROLE_LECTURER,
                           ROLE_TRAINING)
from app.modules.m02_catalog.services import (location_service, room_service, staff_service,
                                              unit_service)
from app.socket_server.registry import Context, PageFilter, Reply, command, only

# Danh sach don vi dung cho o chon Khoa o cac form va bo loc thong ke.
UNIT_LIST_VIEWERS = (ROLE_ADMIN, ROLE_TRAINING, ROLE_AFFAIRS, *FACULTY_ROLES, ROLE_BOARD,
                     ROLE_LECTURER)
ADMIN_ONLY = (ROLE_ADMIN,)


# ---------------- Don vi ----------------

class UnitFilter(BaseModel):
    type: str | None = None


class UnitId(BaseModel):
    unit_id: int


class UnitUpdateData(schemas.UnitUpdate, UnitId):
    pass


@command("DANH_SACH_DON_VI", roles=UNIT_LIST_VIEWERS, data=UnitFilter, returns=list[schemas.UnitOut])
def list_units(ctx: Context, data: UnitFilter):
    return unit_service.list_units(ctx.db, data.type)


@command("THEM_DON_VI", roles=ADMIN_ONLY, data=schemas.UnitCreate, returns=schemas.UnitOut)
def create_unit(ctx: Context, data: schemas.UnitCreate):
    return unit_service.create_unit(ctx.db, data)


@command("SUA_DON_VI", roles=ADMIN_ONLY, data=UnitUpdateData, returns=schemas.UnitOut)
def update_unit(ctx: Context, data: UnitUpdateData):
    return unit_service.update_unit(ctx.db, data.unit_id, only(schemas.UnitUpdate, data))


@command("XOA_DON_VI", roles=ADMIN_ONLY, data=UnitId)
def delete_unit(ctx: Context, data: UnitId):
    return unit_service.delete_unit(ctx.db, data.unit_id)


# ---------------- Can bo ----------------

class StaffFilter(PageFilter):
    unit_id: int | None = None


class StaffId(BaseModel):
    staff_id: int


class StaffUpdateData(schemas.StaffUpdate, StaffId):
    pass


@command("DANH_SACH_CAN_BO", roles=ADMIN_ONLY, data=StaffFilter, returns=list[schemas.StaffOut])
def list_staff(ctx: Context, data: StaffFilter):
    page = staff_service.list_staff(ctx.db, q=data.q, unit_id=data.unit_id, limit=data.limit,
                                    offset=data.offset)
    return Reply(page.items, total=page.total)


@command("THEM_CAN_BO", roles=ADMIN_ONLY, data=schemas.StaffCreate, returns=schemas.StaffOut)
def create_staff(ctx: Context, data: schemas.StaffCreate):
    return staff_service.create_staff(ctx.db, data)


@command("SUA_CAN_BO", roles=ADMIN_ONLY, data=StaffUpdateData, returns=schemas.StaffOut)
def update_staff(ctx: Context, data: StaffUpdateData):
    return staff_service.update_staff(ctx.db, data.staff_id, only(schemas.StaffUpdate, data))


@command("XOA_CAN_BO", roles=ADMIN_ONLY, data=StaffId)
def delete_staff(ctx: Context, data: StaffId):
    return staff_service.delete_staff(ctx.db, data.staff_id)


# ---------------- Dia diem diem danh ----------------

class LocationId(BaseModel):
    location_id: int


class LocationUpdateData(schemas.LocationUpdate, LocationId):
    pass


@command("DANH_SACH_DIA_DIEM", roles=CLASS_VIEWERS, returns=list[schemas.LocationOut])
def list_locations(ctx: Context):
    return location_service.list_locations(ctx.db)


@command("THEM_DIA_DIEM", roles=ACADEMIC_MANAGERS, data=schemas.LocationCreate,
         returns=schemas.LocationOut)
def create_location(ctx: Context, data: schemas.LocationCreate):
    return location_service.create_location(ctx.db, data)


@command("SUA_DIA_DIEM", roles=ACADEMIC_MANAGERS, data=LocationUpdateData, returns=schemas.LocationOut)
def update_location(ctx: Context, data: LocationUpdateData):
    return location_service.update_location(ctx.db, data.location_id,
                                            only(schemas.LocationUpdate, data))


@command("XOA_DIA_DIEM", roles=ACADEMIC_MANAGERS, data=LocationId)
def delete_location(ctx: Context, data: LocationId):
    return location_service.delete_location(ctx.db, data.location_id)


# ---------------- Phong hoc ----------------

class RoomFilter(BaseModel):
    location_id: int | None = None
    building: str | None = None
    q: str | None = None               # tim theo ma hoac ten phong
    only_active: bool = True


class RoomId(BaseModel):
    room_id: int


class RoomUpdateData(schemas.RoomUpdate, RoomId):
    pass


@command("DANH_SACH_PHONG", roles=CLASS_VIEWERS, data=RoomFilter, returns=list[schemas.RoomOut])
def list_rooms(ctx: Context, data: RoomFilter):
    return room_service.list_rooms(ctx.db, location_id=data.location_id, building=data.building,
                                   q=data.q, only_active=data.only_active)


@command("DANH_SACH_TOA_NHA", roles=CLASS_VIEWERS, returns=list[str])
def list_buildings(ctx: Context):
    """Toa nha dang co - de loc nhanh o man quan ly va o chon phong."""
    return room_service.list_buildings(ctx.db)


@command("THEM_PHONG", roles=ACADEMIC_MANAGERS, data=schemas.RoomCreate, returns=schemas.RoomOut)
def create_room(ctx: Context, data: schemas.RoomCreate):
    return room_service.create_room(ctx.db, data)


@command("SUA_PHONG", roles=ACADEMIC_MANAGERS, data=RoomUpdateData, returns=schemas.RoomOut)
def update_room(ctx: Context, data: RoomUpdateData):
    return room_service.update_room(ctx.db, data.room_id, only(schemas.RoomUpdate, data))


@command("XOA_PHONG", roles=ACADEMIC_MANAGERS, data=RoomId)
def delete_room(ctx: Context, data: RoomId):
    return room_service.delete_room(ctx.db, data.room_id)
