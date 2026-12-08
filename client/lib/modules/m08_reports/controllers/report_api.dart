/// MOD-08 Bao cao: chuyen can theo lop, canh bao vang, tep Excel, thong ke tong hop.
library;

import 'dart:typed_data';

import '../../../core/api_client.dart';

class ReportsApi {
  const ReportsApi(this._c);
  final ApiClient _c;

  Future<dynamic> classAttendance(Object classId) => _c.send('BAO_CAO_LOP', data: {'class_id': classId});
  Future<dynamic> warnings({Map<String, dynamic>? query}) =>
      _c.send('CANH_BAO_VANG', data: ApiClient.withoutEmpty(query));
  Future<Uint8List> exportExcel({Map<String, dynamic>? query}) =>
      _c.sendForFile('XUAT_EXCEL', data: ApiClient.withoutEmpty(query));
  Future<dynamic> overview({Map<String, dynamic>? query}) =>
      _c.send('TONG_QUAN', data: ApiClient.withoutEmpty(query));

  /// Tong hop theo lop; chi tiet tung buoi nam o StudentsApi.myAttendance.
  Future<dynamic> myAttendance() => _c.send('BAO_CAO_CUA_TOI');
}
