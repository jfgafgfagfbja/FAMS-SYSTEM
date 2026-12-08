/// MOD-04 Nguoi hoc: sinh vien, dong y sinh trac, phu huynh va lien ket con.
library;

import '../../../core/api_client.dart';

class StudentsApi {
  const StudentsApi(this._c);
  final ApiClient _c;

  Future<PageResult<Map<String, dynamic>>> page({Map<String, dynamic>? query}) =>
      _c.sendPage('DANH_SACH_SINH_VIEN', data: query);
  Future<dynamic> get(Object id) => _c.send('XEM_SINH_VIEN', data: {'student_id': id});
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('THEM_SINH_VIEN', data: data);
  Future<dynamic> update(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_SINH_VIEN', data: {...?data, 'student_id': id});
  Future<dynamic> delete(Object id) => _c.send('XOA_SINH_VIEN', data: {'student_id': id});
  Future<dynamic> attendance(Object id, {Map<String, dynamic>? query}) =>
      _c.send('CHUYEN_CAN_SINH_VIEN', data: {...ApiClient.withoutEmpty(query), 'student_id': id});
  Future<dynamic> myAttendance({Map<String, dynamic>? query}) =>
      _c.send('CHUYEN_CAN_CUA_TOI', data: ApiClient.withoutEmpty(query));
  Future<dynamic> consentPolicy() => _c.send('NOI_DUNG_DONG_Y');
  Future<dynamic> giveConsent(Object id, {Map<String, dynamic>? data}) =>
      _c.send('DONG_Y_SINH_TRAC', data: {...?data, 'student_id': id});
  Future<dynamic> withdrawConsent(Object id) => _c.send('RUT_DONG_Y', data: {'student_id': id});
}

class ParentsApi {
  const ParentsApi(this._c);
  final ApiClient _c;

  Future<PageResult<Map<String, dynamic>>> page({Map<String, dynamic>? query}) =>
      _c.sendPage('DANH_SACH_PHU_HUYNH', data: query);
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('THEM_PHU_HUYNH', data: data);
  Future<dynamic> update(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_PHU_HUYNH', data: {...?data, 'parent_id': id});
  Future<dynamic> delete(Object id) => _c.send('XOA_PHU_HUYNH', data: {'parent_id': id});
  Future<dynamic> children(Object parentId) => _c.send('DANH_SACH_CON', data: {'parent_id': parentId});
  Future<dynamic> linkChild(Object parentId, {Map<String, dynamic>? data}) =>
      _c.send('LIEN_KET_CON', data: {...?data, 'parent_id': parentId});
  Future<dynamic> unlinkChild(Object parentId, Object studentId) =>
      _c.send('BO_LIEN_KET_CON', data: {'parent_id': parentId, 'student_id': studentId});
  Future<dynamic> myPreferences() => _c.send('TUY_CHON_THONG_BAO');
  Future<dynamic> updateMyPreferences({Map<String, dynamic>? data}) => _c.send('SUA_TUY_CHON_THONG_BAO', data: data);
  Future<dynamic> myChildren() => _c.send('CON_CUA_TOI');
  Future<dynamic> childAttendance(Object studentId, {Map<String, dynamic>? query}) =>
      _c.send('CHUYEN_CAN_CUA_CON', data: {...ApiClient.withoutEmpty(query), 'student_id': studentId});
}
