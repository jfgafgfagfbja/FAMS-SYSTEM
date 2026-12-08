import 'dart:typed_data';

import 'package:fams_app/api/api.dart';
import 'package:fams_app/core/api_client.dart';
import 'package:fams_app/core/config.dart';
import 'package:fams_app/core/token_storage.dart';
import 'package:flutter_test/flutter_test.dart';

/// Ghi lai lenh socket va du lieu thay vi gui len mang.
class _RecordingClient extends ApiClient {
  _RecordingClient() : super(storage: TokenStorage());

  final calls = <String>[];

  void _record(String command, Map<String, dynamic>? data) =>
      calls.add(data == null || data.isEmpty ? command : '$command $data');

  @override
  Future<dynamic> send(String command,
          {Map<String, dynamic>? data, List<UploadFile> files = const [], bool public = false}) async =>
      _record(command, data);

  @override
  Future<PageResult<Map<String, dynamic>>> sendPage(String command, {Map<String, dynamic>? data}) async {
    _record(command, data);
    return const PageResult([], 0);
  }

  @override
  Future<Uint8List> sendForFile(String command, {Map<String, dynamic>? data}) async {
    _record(command, data);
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

  test('moi phuong thuc gui dung lenh va khoa', () async {
    final c = _RecordingClient();
    const files = <UploadFile>[];
    final name = {'name': 'A'};
    final expected = <Future<dynamic> Function(), String>{
      () => c.auth.me(): 'THONG_TIN_TAI_KHOAN',
      () => c.auth.forgotPassword(): 'QUEN_MAT_KHAU',
      () => c.auth.resetPassword(): 'DAT_LAI_MAT_KHAU',
      () => c.units.list(query: {'type': 'faculty'}): 'DANH_SACH_DON_VI {type: faculty}',
      () => c.units.create(data: name): 'THEM_DON_VI {name: A}',
      () => c.units.update(2, data: name): 'SUA_DON_VI {name: A, unit_id: 2}',
      () => c.units.delete(2): 'XOA_DON_VI {unit_id: 2}',
      () => c.staff.page(): 'DANH_SACH_CAN_BO',
      () => c.staff.create(): 'THEM_CAN_BO',
      () => c.staff.update(3): 'SUA_CAN_BO {staff_id: 3}',
      () => c.staff.delete(3): 'XOA_CAN_BO {staff_id: 3}',
      () => c.locations.list(): 'DANH_SACH_DIA_DIEM',
      () => c.locations.create(): 'THEM_DIA_DIEM',
      () => c.locations.update(4): 'SUA_DIA_DIEM {location_id: 4}',
      () => c.locations.delete(4): 'XOA_DIA_DIEM {location_id: 4}',
      () => c.rooms.list(query: {'q': '', 'only_active': false}): 'DANH_SACH_PHONG {only_active: false}',
      () => c.rooms.buildings(): 'DANH_SACH_TOA_NHA',
      () => c.rooms.create(): 'THEM_PHONG',
      () => c.rooms.update(5, data: {'capacity': null}): 'SUA_PHONG {capacity: null, room_id: 5}',
      () => c.rooms.delete(5): 'XOA_PHONG {room_id: 5}',
      () => c.lecturers.page(): 'DANH_SACH_GIANG_VIEN',
      () => c.lecturers.todaySchedules(): 'LICH_DAY_HOM_NAY',
      () => c.lecturers.create(): 'THEM_GIANG_VIEN',
      () => c.lecturers.update(6): 'SUA_GIANG_VIEN {lecturer_id: 6}',
      () => c.lecturers.delete(6): 'XOA_GIANG_VIEN {lecturer_id: 6}',
      () => c.classes.page(): 'DANH_SACH_LOP',
      () => c.classes.get(1): 'XEM_LOP {class_id: 1}',
      () => c.classes.create(): 'THEM_LOP',
      () => c.classes.update(1): 'SUA_LOP {class_id: 1}',
      () => c.classes.delete(1): 'XOA_LOP {class_id: 1}',
      () => c.classes.students(1): 'SINH_VIEN_CUA_LOP {class_id: 1}',
      () => c.classes.schedules(1): 'LICH_CUA_LOP {class_id: 1}',
      () => c.classes.enroll(1, 9): 'GHI_DANH {class_id: 1, student_id: 9}',
      () => c.classes.unenroll(1, 9): 'HUY_GHI_DANH {class_id: 1, student_id: 9}',
      () => c.classes.createSchedule(): 'THEM_LICH',
      () => c.classes.updateSchedule(4): 'SUA_LICH {schedule_id: 4}',
      () => c.classes.deleteSchedule(4): 'XOA_LICH {schedule_id: 4}',
      () => c.schedules.page(): 'DANH_SACH_LICH',
      () => c.schedules.week(query: {'start': '2026-12-07'}): 'LICH_TUAN {start: 2026-12-07}',
      () => c.students.page(): 'DANH_SACH_SINH_VIEN',
      () => c.students.get(7): 'XEM_SINH_VIEN {student_id: 7}',
      () => c.students.create(): 'THEM_SINH_VIEN',
      () => c.students.update(7): 'SUA_SINH_VIEN {student_id: 7}',
      () => c.students.delete(7): 'XOA_SINH_VIEN {student_id: 7}',
      () => c.students.myAttendance(query: {'semester': null}): 'CHUYEN_CAN_CUA_TOI',
      () => c.students.attendance(7, query: {'semester': '2026.1'}): 'CHUYEN_CAN_SINH_VIEN {semester: 2026.1, student_id: 7}',
      () => c.students.consentPolicy(): 'NOI_DUNG_DONG_Y',
      () => c.students.giveConsent(7, data: {'agreed': true}): 'DONG_Y_SINH_TRAC {agreed: true, student_id: 7}',
      () => c.students.withdrawConsent(7): 'RUT_DONG_Y {student_id: 7}',
      () => c.parents.page(): 'DANH_SACH_PHU_HUYNH',
      () => c.parents.create(): 'THEM_PHU_HUYNH',
      () => c.parents.update(5): 'SUA_PHU_HUYNH {parent_id: 5}',
      () => c.parents.delete(5): 'XOA_PHU_HUYNH {parent_id: 5}',
      () => c.parents.children(5): 'DANH_SACH_CON {parent_id: 5}',
      () => c.parents.linkChild(5, data: {'student_code': 'SV1'}): 'LIEN_KET_CON {student_code: SV1, parent_id: 5}',
      () => c.parents.unlinkChild(5, 7): 'BO_LIEN_KET_CON {parent_id: 5, student_id: 7}',
      () => c.parents.myPreferences(): 'TUY_CHON_THONG_BAO',
      () => c.parents.updateMyPreferences(data: {'notify_email': true}): 'SUA_TUY_CHON_THONG_BAO {notify_email: true}',
      () => c.parents.myChildren(): 'CON_CUA_TOI',
      () => c.parents.childAttendance(7): 'CHUYEN_CAN_CUA_CON {student_id: 7}',
      () => c.faces.enroll(7, files: files): 'DANG_KY_KHUON_MAT {student_id: 7}',
      () => c.faces.mine(): 'KHUON_MAT_CUA_TOI',
      () => c.faces.deleteMine(): 'XOA_KHUON_MAT_CUA_TOI',
      () => c.faces.acknowledge(11): 'XAC_NHAN_KET_QUA_KHUON_MAT {embedding_id: 11}',
      () => c.faces.pending(): 'KHUON_MAT_CHO_DUYET',
      () => c.faces.approve(11): 'DUYET_KHUON_MAT {embedding_id: 11}',
      () => c.faces.reject(11, data: {'reason': 'mo'}): 'TU_CHOI_KHUON_MAT {reason: mo, embedding_id: 11}',
      () => c.sessions.list(query: {'status': 'open'}): 'DANH_SACH_PHIEN {status: open}',
      () => c.sessions.get(8): 'XEM_PHIEN {session_id: 8}',
      () => c.sessions.open(): 'MO_PHIEN',
      () => c.sessions.close(8): 'DONG_PHIEN {session_id: 8}',
      () => c.sessions.roster(8): 'DANH_SACH_LOP_PHIEN {session_id: 8}',
      () => c.sessions.recognize(8, files: files): 'NHAN_DIEN {session_id: 8}',
      () => c.sessions.manual(8, data: {'student_id': 3}): 'XAC_NHAN_TAY {student_id: 3, session_id: 8}',
      () => c.sessions.checkinInfo(8): 'THONG_TIN_TU_DIEM_DANH {session_id: 8}',
      () => c.sessions.selfCheckin(8, fields: {'latitude': 16.0}, files: files): 'TU_DIEM_DANH {latitude: 16.0, session_id: 8}',
      () => c.sessions.records(8): 'KET_QUA_PHIEN {session_id: 8}',
      () => c.sessions.updateRecord(8, 20, data: {'status': 'late'}): 'SUA_KET_QUA {status: late, session_id: 8, record_id: 20}',
      () => c.sessions.recordAudits(8, 20): 'LICH_SU_SUA_KET_QUA {session_id: 8, record_id: 20}',
      () => c.leaveRequests.list(): 'DANH_SACH_DON_XIN_PHEP',
      () => c.leaveRequests.create(): 'NOP_DON_XIN_PHEP',
      () => c.leaveRequests.approve(5, data: {'note': ''}): 'DUYET_DON {note: , leave_id: 5}',
      () => c.leaveRequests.reject(5): 'TU_CHOI_DON {leave_id: 5}',
      () => c.leaveRequests.acknowledge(5): 'XAC_NHAN_KET_QUA_DON {leave_id: 5}',
      () => c.reports.classAttendance(1): 'BAO_CAO_LOP {class_id: 1}',
      () => c.reports.warnings(query: {'class_id': 1}): 'CANH_BAO_VANG {class_id: 1}',
      () => c.reports.exportExcel(query: {'class_id': 1}): 'XUAT_EXCEL {class_id: 1}',
      () => c.reports.overview(): 'TONG_QUAN',
      () => c.reports.myAttendance(): 'BAO_CAO_CUA_TOI',
      () => c.notifications.list(): 'DANH_SACH_THONG_BAO',
      () => c.notifications.unreadCount(): 'SO_THONG_BAO_CHUA_DOC',
      () => c.notifications.read(6): 'DOC_THONG_BAO {notification_id: 6}',
      () => c.notifications.readAll(): 'DOC_TAT_CA_THONG_BAO',
      () => c.auditLogs.page(): 'NHAT_KY_HE_THONG',
    };
    for (final entry in expected.entries) {
      c.calls.clear();
      await entry.key();
      expect(c.calls, [entry.value]);
    }
  });
}
