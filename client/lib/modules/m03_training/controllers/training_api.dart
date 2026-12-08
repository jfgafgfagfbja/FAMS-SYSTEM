/// MOD-03 Dao tao: giang vien, lop hoc phan, ghi danh, lich hoc.
library;

import '../../../core/api_client.dart';

class LecturersApi {
  const LecturersApi(this._c);
  final ApiClient _c;

  Future<PageResult<Map<String, dynamic>>> page({Map<String, dynamic>? query}) =>
      _c.sendPage('DANH_SACH_GIANG_VIEN', data: query);
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('THEM_GIANG_VIEN', data: data);
  Future<dynamic> update(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_GIANG_VIEN', data: {...?data, 'lecturer_id': id});
  Future<dynamic> delete(Object id) => _c.send('XOA_GIANG_VIEN', data: {'lecturer_id': id});
  Future<dynamic> todaySchedules() => _c.send('LICH_DAY_HOM_NAY');
}

class ClassesApi {
  const ClassesApi(this._c);
  final ApiClient _c;

  Future<PageResult<Map<String, dynamic>>> page({Map<String, dynamic>? query}) =>
      _c.sendPage('DANH_SACH_LOP', data: query);
  Future<dynamic> get(Object id) => _c.send('XEM_LOP', data: {'class_id': id});
  Future<dynamic> create({Map<String, dynamic>? data}) => _c.send('THEM_LOP', data: data);
  Future<dynamic> update(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_LOP', data: {...?data, 'class_id': id});
  Future<dynamic> delete(Object id) => _c.send('XOA_LOP', data: {'class_id': id});
  Future<dynamic> students(Object id) => _c.send('SINH_VIEN_CUA_LOP', data: {'class_id': id});
  Future<dynamic> schedules(Object id) => _c.send('LICH_CUA_LOP', data: {'class_id': id});
  Future<dynamic> enroll(Object classId, Object studentId) =>
      _c.send('GHI_DANH', data: {'class_id': classId, 'student_id': studentId});
  Future<dynamic> unenroll(Object classId, Object studentId) =>
      _c.send('HUY_GHI_DANH', data: {'class_id': classId, 'student_id': studentId});
  Future<dynamic> createSchedule({Map<String, dynamic>? data}) => _c.send('THEM_LICH', data: data);
  Future<dynamic> updateSchedule(Object id, {Map<String, dynamic>? data}) =>
      _c.send('SUA_LICH', data: {...?data, 'schedule_id': id});
  Future<dynamic> deleteSchedule(Object id) => _c.send('XOA_LICH', data: {'schedule_id': id});
}

class SchedulesApi {
  const SchedulesApi(this._c);
  final ApiClient _c;

  Future<PageResult<Map<String, dynamic>>> page({Map<String, dynamic>? query}) =>
      _c.sendPage('DANH_SACH_LICH', data: query);
  Future<dynamic> week({Map<String, dynamic>? query}) =>
      _c.send('LICH_TUAN', data: ApiClient.withoutEmpty(query));
}
