/// PH7-PH9: bao cao, thong ke, thong bao, nhat ky he thong.
library;

import 'dart:typed_data';

import '../core/api_client.dart';
export '../modules/m07_notifications/controllers/notifications_api.dart';
export '../modules/m09_audit/controllers/audit_logs_api.dart';

class ReportsApi {
  const ReportsApi(this._c);
  final ApiClient _c;

  Future<dynamic> classAttendance(Object classId) => _c.get('/reports/attendance/$classId');
  Future<dynamic> warnings({Map<String, dynamic>? query}) => _c.get('/reports/attendance/warnings', query: query);
  Future<Uint8List> exportExcel({Map<String, dynamic>? query}) => _c.getBytes('/reports/attendance/export', query: query);
  Future<dynamic> overview({Map<String, dynamic>? query}) => _c.get('/reports/overview', query: query);
  Future<dynamic> myAttendance() => _c.get('/reports/my-attendance');
}
