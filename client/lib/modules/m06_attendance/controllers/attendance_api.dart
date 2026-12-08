/// MOD-06 Diem danh: phien, ghi nhan, sua ket qua, don xin phep vang.
library;

import '../../../core/api_client.dart';

class SessionsApi {
  const SessionsApi(this._c);
  final ApiClient _c;

  Future<dynamic> list({Map<String, dynamic>? query}) =>
      _c.send('DANH_SACH_PHIEN', data: ApiClient.withoutEmpty(query));
  Future<dynamic> get(Object id) => _c.send('XEM_PHIEN', data: {'session_id': id});
  Future<dynamic> open({Map<String, dynamic>? data}) => _c.send('MO_PHIEN', data: data);
  Future<dynamic> close(Object id) => _c.send('DONG_PHIEN', data: {'session_id': id});
  Future<dynamic> roster(Object id) => _c.send('DANH_SACH_LOP_PHIEN', data: {'session_id': id});
  Future<dynamic> recognize(Object id, {required List<UploadFile> files}) =>
      _c.send('NHAN_DIEN', data: {'session_id': id}, files: files);
  Future<dynamic> manual(Object id, {Map<String, dynamic>? data}) =>
      _c.send('XAC_NHAN_TAY', data: {...?data, 'session_id': id});
  Future<dynamic> checkinInfo(Object id) => _c.send('THONG_TIN_TU_DIEM_DANH', data: {'session_id': id});
  Future<dynamic> selfCheckin(Object id, {Map<String, dynamic> fields = const {}, required List<UploadFile> files}) =>
      _c.send('TU_DIEM_DANH', data: {...fields, 'session_id': id}, files: files);
  Future<dynamic> records(Object id) => _c.send('KET_QUA_PHIEN', data: {'session_id': id});
  Future<dynamic> updateRecord(Object sessionId, Object recordId, {Map<String, dynamic>? data}) =>
      _c.send('SUA_KET_QUA', data: {...?data, 'session_id': sessionId, 'record_id': recordId});
  Future<dynamic> recordAudits(Object sessionId, Object recordId) =>
      _c.send('LICH_SU_SUA_KET_QUA', data: {'session_id': sessionId, 'record_id': recordId});
}

/// Don xin phep vang: SV nop, GV lop / Lanh dao Khoa duyet, SV xac nhan ket qua.
class LeaveRequestsApi {
  const LeaveRequestsApi(this._c);
  final ApiClient _c;

  Future<dynamic> list({Map<String, dynamic>? query}) =>
      _c.send('DANH_SACH_DON_XIN_PHEP', data: ApiClient.withoutEmpty(query));
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('NOP_DON_XIN_PHEP', data: data);
  Future<dynamic> approve(Object id, {Map<String, dynamic>? data}) => _c.send('DUYET_DON', data: {...?data, 'leave_id': id});
  Future<dynamic> reject(Object id, {Map<String, dynamic>? data}) => _c.send('TU_CHOI_DON', data: {...?data, 'leave_id': id});
  Future<dynamic> acknowledge(Object id) => _c.send('XAC_NHAN_KET_QUA_DON', data: {'leave_id': id});
}
