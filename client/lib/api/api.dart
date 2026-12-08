/// Cac lenh client gui len server, nhom theo mo-dun nghiep vu.
///
/// Moi lenh socket duoc khai bao DUNG MOT LAN o cac lop duoi day; trang giao dien goi theo ten nghiep vu:
///
///     final api = context.read<ApiClient>();
///     final page = await api.classes.page(query: {'q': q});
///     await api.sessions.close(sessionId);
///
/// ApiClient (core/api_client.dart) lo phan truyen tai: noi socket, dang nhap lai sau khi rot mang, doi goi
/// tin loi thanh thong bao. Cac lop o day chi ghep ten lenh va du lieu - trang tu doi ket qua sang model.
library;

import '../core/api_client.dart';
import '../modules/m01_auth/controllers/auth_api.dart';
import '../modules/m02_catalog/controllers/catalog_api.dart';
import '../modules/m07_notifications/controllers/notifications_api.dart';
import '../modules/m09_audit/controllers/audit_logs_api.dart';
import '../modules/m06_attendance/controllers/attendance_api.dart';
import '../modules/m04_learners/controllers/learners_api.dart';
import '../modules/m05_faces/controllers/faces_api.dart';
import '../modules/m08_reports/controllers/report_api.dart';
import '../modules/m03_training/controllers/training_api.dart';

// Lop API cua mo-dun da chuyen vao modules/mXX_<ten>/controllers/ van duoc export o day,
// nen trang cu chi can import 'api/api.dart' nhu truoc.
export '../modules/m01_auth/controllers/auth_api.dart';
export '../modules/m02_catalog/controllers/catalog_api.dart';
export '../modules/m07_notifications/controllers/notifications_api.dart';
export '../modules/m09_audit/controllers/audit_logs_api.dart';
export '../modules/m06_attendance/controllers/attendance_api.dart';
export '../modules/m04_learners/controllers/learners_api.dart';
export '../modules/m05_faces/controllers/faces_api.dart';
export '../modules/m08_reports/controllers/report_api.dart';
export '../modules/m03_training/controllers/training_api.dart';

extension FamsApi on ApiClient {
  AuthApi get auth => AuthApi(this);
  UnitsApi get units => UnitsApi(this);
  StaffApi get staff => StaffApi(this);
  LocationsApi get locations => LocationsApi(this);
  RoomsApi get rooms => RoomsApi(this);
  LecturersApi get lecturers => LecturersApi(this);
  ClassesApi get classes => ClassesApi(this);
  SchedulesApi get schedules => SchedulesApi(this);
  StudentsApi get students => StudentsApi(this);
  ParentsApi get parents => ParentsApi(this);
  FacesApi get faces => FacesApi(this);
  SessionsApi get sessions => SessionsApi(this);
  LeaveRequestsApi get leaveRequests => LeaveRequestsApi(this);
  ReportsApi get reports => ReportsApi(this);
  NotificationsApi get notifications => NotificationsApi(this);
  AuditLogsApi get auditLogs => AuditLogsApi(this);
}
