import 'dart:typed_data';

import 'package:fams_app/api/api.dart';
import 'package:fams_app/core/api_client.dart';
import 'package:fams_app/core/config.dart';
import 'package:fams_app/core/token_storage.dart';
import 'package:flutter_test/flutter_test.dart';

/// Ghi lai lenh socket (mo-dun da chuyen) hoac dong tu + duong dan (mo-dun chua chuyen) - khong goi mang.
class _RecordingClient extends ApiClient {
  _RecordingClient() : super(storage: TokenStorage());

  final calls = <String>[];

  @override
  Future<dynamic> send(String command,
          {Map<String, dynamic>? data, List<UploadFile> files = const [], bool public = false}) async =>
      calls.add(data == null ? command : '$command $data');

  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async => calls.add('GET $path');

  @override
  Future<PageResult<Map<String, dynamic>>> getPage(String path, {Map<String, dynamic>? query}) async {
    calls.add('GET $path');
    return const PageResult([], 0);
  }

  @override
  Future<dynamic> post(String path, {Object? data}) async => calls.add('POST $path');

  @override
  Future<dynamic> patch(String path, {Object? data}) async => calls.add('PATCH $path');

  @override
  Future<dynamic> delete(String path) async => calls.add('DELETE $path');

  @override
  Future<dynamic> postMultipart(String path,
          {Map<String, Object?> fields = const {}, required List<UploadFile> files}) async =>
      calls.add('POST $path');

  @override
  Future<Uint8List> getBytes(String path, {Map<String, dynamic>? query}) async {
    calls.add('GET $path');
    return Uint8List(0);
  }
}

void main() {
  group('ServerAddress', () {
    test('doc IP va cong, thieu cong thi dung 9999', () {
      expect(ServerAddress.tryParse(' 192.168.1.10:6000 '), const ServerAddress('192.168.1.10', 6000));
      expect(ServerAddress.tryParse('may-chu'), const ServerAddress('may-chu', 9999));
      expect('${ServerAddress.tryParse('10.0.0.5')}', '10.0.0.5:9999');
    });

    test('tu choi dia chi web va cong sai', () {
      for (final text in ['', 'http://10.0.0.5:8100', '10.0.0.5/api', '10.0.0.5:0', '10.0.0.5:70000', 'a b']) {
        expect(ServerAddress.tryParse(text), isNull, reason: text);
      }
    });
  });

  test('moi phuong thuc goi dung lenh socket (hoac duong dan cu neu chua chuyen)', () async {
    final c = _RecordingClient();
    const files = <UploadFile>[];
    final expected = <Future<dynamic> Function(), String>{
      () => c.auth.me(): 'THONG_TIN_TAI_KHOAN',
      () => c.auth.forgotPassword(): 'QUEN_MAT_KHAU',
      () => c.auth.resetPassword(): 'DAT_LAI_MAT_KHAU',
      () => c.units.list(): 'GET /units',
      () => c.units.update(2): 'PATCH /units/2',
      () => c.staff.delete(3): 'DELETE /staff/3',
      () => c.locations.create(): 'POST /locations',
      () => c.rooms.buildings(): 'GET /rooms/buildings',
      () => c.lecturers.todaySchedules(): 'LICH_DAY_HOM_NAY',
      () => c.classes.page(): 'GET /classes',
      () => c.classes.enroll(1, 9): 'POST /classes/1/enroll/9',
      () => c.classes.unenroll(1, 9): 'DELETE /classes/1/enroll/9',
      () => c.classes.createSchedule(): 'POST /classes/schedules',
      () => c.classes.updateSchedule(4): 'PATCH /classes/schedules/4',
      () => c.schedules.week(): 'GET /schedules/week',
      () => c.students.myAttendance(): 'GET /students/me/attendance',
      () => c.students.attendance(7): 'GET /students/7/attendance',
      () => c.students.consentPolicy(): 'GET /students/consent-policy',
      () => c.students.giveConsent(7): 'POST /students/7/consent',
      () => c.students.withdrawConsent(7): 'POST /students/7/consent/withdraw',
      () => c.parents.unlinkChild(5, 7): 'DELETE /parents/5/children/7',
      () => c.parents.myPreferences(): 'GET /parents/me/preferences',
      () => c.parents.childAttendance(7): 'GET /parents/me/children/7/attendance',
      () => c.faces.enroll(7, files: files): 'POST /faces/enroll/7',
      () => c.faces.reject(11): 'PATCH /faces/11/reject',
      () => c.faces.acknowledge(11): 'POST /faces/mine/11/acknowledge',
      () => c.leaveRequests.list(): 'GET /leave-requests',
      () => c.leaveRequests.create(): 'POST /leave-requests',
      () => c.leaveRequests.approve(5): 'PATCH /leave-requests/5/approve',
      () => c.leaveRequests.reject(5): 'PATCH /leave-requests/5/reject',
      () => c.leaveRequests.acknowledge(5): 'POST /leave-requests/5/acknowledge',
      () => c.sessions.open(): 'MO_PHIEN',
      () => c.sessions.close(8): 'DONG_PHIEN {session_id: 8}',
      () => c.sessions.recognize(8, files: files): 'NHAN_DIEN {session_id: 8}',
      () => c.sessions.roster(8): 'DANH_SACH_LOP_PHIEN {session_id: 8}',
      () => c.sessions.manual(8, data: {'student_id': 3}): 'XAC_NHAN_TAY {session_id: 8, student_id: 3}',
      () => c.sessions.selfCheckin(8, files: files): 'POST /sessions/8/self-checkin',
      () => c.sessions.updateRecord(8, 20): 'PATCH /sessions/8/records/20',
      () => c.sessions.recordAudits(8, 20): 'GET /sessions/8/records/20/audits',
      () => c.reports.classAttendance(1): 'GET /reports/attendance/1',
      () => c.reports.warnings(): 'GET /reports/attendance/warnings',
      () => c.reports.exportExcel(): 'GET /reports/attendance/export',
      () => c.reports.overview(): 'GET /reports/overview',
      () => c.notifications.read(6): 'POST /notifications/6/read',
      () => c.notifications.readAll(): 'POST /notifications/read-all',
      () => c.auditLogs.page(): 'GET /audit-logs',
    };
    for (final entry in expected.entries) {
      c.calls.clear();
      await entry.key();
      expect(c.calls, [entry.value]);
    }
  });
}
