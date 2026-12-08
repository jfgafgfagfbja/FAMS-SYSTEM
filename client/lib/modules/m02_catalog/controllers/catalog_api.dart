/// MOD-02 Danh muc: don vi, can bo, dia diem diem danh, phong hoc.
library;

import '../../../core/api_client.dart';

class UnitsApi {
  const UnitsApi(this._c);
  final ApiClient _c;

  Future<dynamic> list({Map<String, dynamic>? query}) =>
      _c.send('DANH_SACH_DON_VI', data: ApiClient.withoutEmpty(query));
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('THEM_DON_VI', data: data);
  Future<dynamic> update(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_DON_VI', data: {...?data, 'unit_id': id});
  Future<dynamic> delete(Object id) => _c.send('XOA_DON_VI', data: {'unit_id': id});
}

class StaffApi {
  const StaffApi(this._c);
  final ApiClient _c;

  Future<PageResult<Map<String, dynamic>>> page({Map<String, dynamic>? query}) =>
      _c.sendPage('DANH_SACH_CAN_BO', data: query);
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('THEM_CAN_BO', data: data);
  Future<dynamic> update(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_CAN_BO', data: {...?data, 'staff_id': id});
  Future<dynamic> delete(Object id) => _c.send('XOA_CAN_BO', data: {'staff_id': id});
}

class LocationsApi {
  const LocationsApi(this._c);
  final ApiClient _c;

  Future<dynamic> list() => _c.send('DANH_SACH_DIA_DIEM');
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('THEM_DIA_DIEM', data: data);
  Future<dynamic> update(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_DIA_DIEM', data: {...?data, 'location_id': id});
  Future<dynamic> delete(Object id) => _c.send('XOA_DIA_DIEM', data: {'location_id': id});
}

class RoomsApi {
  const RoomsApi(this._c);
  final ApiClient _c;

  Future<dynamic> list({Map<String, dynamic>? query}) =>
      _c.send('DANH_SACH_PHONG', data: ApiClient.withoutEmpty(query));
  Future<dynamic> buildings() => _c.send('DANH_SACH_TOA_NHA');
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('THEM_PHONG', data: data);
  Future<dynamic> update(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_PHONG', data: {...?data, 'room_id': id});
  Future<dynamic> delete(Object id) => _c.send('XOA_PHONG', data: {'room_id': id});
}
