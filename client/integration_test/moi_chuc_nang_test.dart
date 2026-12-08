import 'dart:io';
import 'dart:ui' as ui;

import 'package:camera_platform_interface/camera_platform_interface.dart';
import 'package:fams_app/api/api.dart';
import 'package:fams_app/core/api_client.dart';
import 'package:fams_app/core/formatters.dart';
import 'package:fams_app/core/token_storage.dart';
import 'package:fams_app/main.dart' as app;
import 'package:fams_app/modules/m01_auth/controllers/auth_controller.dart';
import 'package:fams_app/router.dart';
import 'package:fams_app/widgets/app_shell.dart';
import 'package:fams_app/widgets/common.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:geolocator_platform_interface/geolocator_platform_interface.dart';
import 'package:go_router/go_router.dart';
import 'package:integration_test/integration_test.dart';
import 'package:provider/provider.dart';

/// Ung dung Windows THAT noi socket toi server THAT:
///   1. Cac viec di qua nhieu vai tro: duyet khuon mat, don xin phep, tu diem danh, sua ket qua, bao cao.
///   2. Dang nhap lan luot 9 vai tro, mo moi trang vai tro do duoc vao, khong trang nao bao loi.
///
/// CHI chay voi CSDL thu (test co ghi du lieu): seed.py + tools/chuan_bi_demo.py --anh ANH_MAT, roi
///   flutter test integration_test/moi_chuc_nang_test.dart -d windows --dart-define=FAMS_SERVER=127.0.0.1:9997
///       --dart-define=ANH_MAT=D:/anh/mat.jpg --dart-define=THU_MUC_ANH=D:/anh/chup
const _facePath = String.fromEnvironment('ANH_MAT');
const _shotDir = String.fromEnvironment('THU_MUC_ANH');

const _accounts = {
  'admin': ('admin@fams.edu.vn', 'admin123'),
  'pdt': ('pdt01@fams.edu.vn', 'pdt12345'),
  'ctsv': ('ctsv01@fams.edu.vn', 'ctsv1234'),
  'vpk': ('khoa.cntt@fams.edu.vn', 'khoa1234'),
  'ldk': ('ldk.cntt@fams.edu.vn', 'ldk12345'),
  'ban': ('ban01@fams.edu.vn', 'ban12345'),
  'gv': ('gv01@fams.edu.vn', 'gv123'),
  'sv': ('sv01@fams.edu.vn', 'sv123'),
  'ph': ('ph01@fams.edu.vn', 'ph123'),
};

/// Toa do co so chinh trong seed.py.
const _latitude = 16.0322, _longitude = 108.2213;

class _NoCamera extends CameraPlatform {
  @override
  Future<List<CameraDescription>> availableCameras() async => const [];
}

/// Dang dung tai truong - khong hoi vi tri that cua may.
class _AtSchool extends GeolocatorPlatform {
  @override
  Future<bool> isLocationServiceEnabled() async => true;
  @override
  Future<LocationPermission> checkPermission() async => LocationPermission.always;
  @override
  Future<LocationPermission> requestPermission() async => LocationPermission.always;
  @override
  Future<Position> getCurrentPosition({LocationSettings? locationSettings}) async => Position(
        latitude: _latitude,
        longitude: _longitude,
        timestamp: DateTime.now(),
        accuracy: 10,
        altitude: 0,
        altitudeAccuracy: 0,
        heading: 0,
        headingAccuracy: 0,
        speed: 0,
        speedAccuracy: 0,
      );
}

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  Future<void> waitFor(WidgetTester tester, bool Function() done, String what, {int seconds = 30}) async {
    for (var i = 0; i < seconds * 10; i++) {
      await tester.pump(const Duration(milliseconds: 100));
      if (done()) return;
    }
    fail('Cho qua $seconds giay: $what');
  }

  Future<void> shot(WidgetTester tester, String name) async {
    if (_shotDir.isEmpty) return;
    await tester.pump(const Duration(milliseconds: 400));
    final view = tester.binding.renderViews.first;
    final image = await (view.debugLayer! as OffsetLayer).toImage(view.paintBounds);
    final png = await image.toByteData(format: ui.ImageByteFormat.png);
    File('$_shotDir/$name.png').writeAsBytesSync(png!.buffer.asUint8List());
  }

  testWidgets('moi chuc nang qua socket TCP', (tester) async {
    CameraPlatform.instance = _NoCamera();
    GeolocatorPlatform.instance = _AtSchool();
    // Giu lai phien va dia chi server nguoi dung dang luu tren may nay, xong test thi tra lai.
    const keys = [TokenStorage.accessTokenKey, TokenStorage.refreshTokenKey, TokenStorage.serverAddressKey, TokenStorage.themeModeKey];
    final saved = {for (final key in keys) key: await TokenStorage().read(key)};
    addTearDown(() async {
      for (final entry in saved.entries) {
        await TokenStorage().write(entry.key, entry.value);
      }
    });
    for (final key in keys) {
      await TokenStorage().write(key, null);
    }
    await TokenStorage().write(TokenStorage.themeModeKey, 'light');
    await app.main();
    await waitFor(tester, () => find.text('Đã kết nối').evaluate().isNotEmpty, 'noi duoc server');

    final context = tester.element(find.byType(Scaffold).first);
    final auth = context.read<AuthController>();
    final ApiClient api = auth.api;
    Future<void> loginAs(String who) async {
      if (auth.status == AuthStatus.authenticated) await auth.logout();
      await auth.login(_accounts[who]!.$1, _accounts[who]!.$2);
    }

    // ---------------- 1. Viec di qua nhieu vai tro ----------------
    final face = File(_facePath).readAsBytesSync();
    final today = DateTime.now();

    await loginAs('admin');
    final unit = await api.units.create(data: {'code': 'K-THU', 'name': 'Khoa Thu', 'type': 'faculty'});
    expect((await api.units.update(unit['id'], data: {'name': 'Khoa Moi'}))['name'], 'Khoa Moi');
    await api.units.delete(unit['id']);
    final students = (await api.students.page(query: {'q': 'SV0002', 'limit': 5}));
    expect(students.total, 1);
    final sv02 = students.items.single['id'] as int;

    // Dang ky khuon mat -> P.CTSV xem anh, duyet -> sinh vien xac nhan ket qua
    final policy = await api.students.consentPolicy();
    await api.students.giveConsent(sv02, data: {'agreed': true, 'version': policy['version'], 'method': 'paper'});
    final photo = [UploadFile('images', face, 'mat.jpg')];
    final duplicate = await api.faces.enroll(sv02, files: photo); // mat nay da la cua SV0001
    expect(duplicate['ok'], isFalse);
    expect(duplicate['message'], contains('qua giong'));
    await loginAs('sv');
    final me = auth.me!.studentId!;
    final enrolled = await api.faces.enroll(me, files: photo);
    expect(enrolled['ok'], isTrue, reason: '$enrolled');
    await loginAs('ctsv');
    final pending = (await api.faces.pending() as List).single;
    expect((await api.loadImage(pending['source_image'] as String)).length, greaterThan(1000));
    await api.faces.reject(pending['id'], data: {'reason': 'Ảnh trùng với ảnh đã có'});
    await loginAs('sv');
    final rejected = (await api.faces.mine() as List).firstWhere((f) => f['id'] == pending['id']);
    expect(rejected['reject_reason'], 'Ảnh trùng với ảnh đã có');
    expect((await api.faces.acknowledge(pending['id']))['student_ack_at'], isNotNull);

    // Don xin phep: sinh vien nop -> giang vien duyet -> sinh vien xac nhan
    final nextWeek = isoDate(today.add(const Duration(days: 7)));
    final slots = await api.schedules.week(query: {'start': nextWeek}) as List;
    final demo = slots.firstWhere((s) => s['class_code'] == 'DEMO.SOCKET');
    final leave = await api.leaveRequests
        .create(data: {'schedule_id': demo['schedule_id'], 'absence_date': demo['date'], 'reason': 'Khám bệnh'});
    await loginAs('gv');
    expect((await api.notifications.unreadCount())['count'], greaterThan(0));
    expect((await api.leaveRequests.approve(leave['id'], data: {'note': ''}))['status'], 'approved');
    await api.notifications.readAll();
    expect((await api.notifications.unreadCount())['count'], 0);

    // Mo phien -> sinh vien tu diem danh bang anh + vi tri -> giang vien sua ket qua, dong phien
    final lesson = (await api.lecturers.todaySchedules() as List).firstWhere((s) => s['class_code'] == 'DEMO.SOCKET');
    final session = await api.sessions.open(data: {'schedule_id': lesson['schedule_id'], 'session_date': isoDate(today)});
    final sessionId = session['id'] as int;
    await loginAs('sv');
    await api.leaveRequests.acknowledge(leave['id']);
    final selfie = [UploadFile('frame', face, 'selfie.jpg')];
    final far = await api.sessions.selfCheckin(sessionId, fields: {'latitude': 21.0, 'longitude': 105.8, 'accuracy': 10.0}, files: selfie);
    expect(far['status'], 'out_of_range');
    final checked = await api.sessions
        .selfCheckin(sessionId, fields: {'latitude': _latitude, 'longitude': _longitude, 'accuracy': 10.0, 'is_mocked': false}, files: selfie);
    expect(checked['status'], 'recognized', reason: '$checked');
    await loginAs('gv');
    final record = (await api.sessions.records(sessionId) as List).single;
    expect(record['source'], 'selfie');
    await api.sessions.updateRecord(sessionId, record['id'], data: {'status': 'late', 'reason': 'Vào lớp muộn'});
    expect((await api.sessions.recordAudits(sessionId, record['id']) as List).single['new_status'], 'late');
    expect((await api.sessions.close(sessionId))['absent'], 1);
    final classId = lesson['class_id'] as int;
    expect(await api.reports.classAttendance(classId), hasLength(2));
    final semester = (await api.classes.get(classId))['semester'];
    final excel = await api.reports.exportExcel(query: {'class_id': classId, 'semester': semester});
    expect(String.fromCharCodes(excel.take(2)), 'PK'); // tep .xlsx la tep nen

    // ---------------- 2. Mo moi trang cua tung vai tro ----------------
    final paths = [
      '/', '/account', '/schedule', '/my-attendance', '/face', '/self-checkin/$sessionId', '/children', '/children/1',
      '/notifications', '/leave-requests', '/sessions', '/sessions/$sessionId', '/reports?class=$classId', '/overview',
      '/classes', '/classes/$classId', '/students', '/students/1', '/enroll-face/1', '/lecturers', '/class-schedules',
      '/face-review', '/parents', '/locations', '/rooms', '/units', '/staff', '/audit-logs', //
    ];
    final problems = <String>[];
    var opened = 0;
    for (final who in _accounts.keys) {
      await loginAs(who);
      await waitFor(tester, () => find.byType(AppShell).evaluate().isNotEmpty, 'vao trang chu ($who)');
      for (final path in paths) {
        if (!canAccess(auth.role, Uri.parse(path).path)) continue;
        GoRouter.of(tester.element(find.byType(AppShell))).go(path);
        await tester.pump(const Duration(milliseconds: 300));
        await waitFor(tester, () => find.byType(CircularProgressIndicator).evaluate().isEmpty, '$who $path tai xong');
        opened++;
        for (final error in tester.widgetList<ErrorView>(find.byType(ErrorView))) {
          problems.add('$who $path: ${error.message}');
        }
        final exception = tester.takeException();
        if (exception != null) problems.add('$who $path: $exception');
        await shot(tester, '$who${path.replaceAll(RegExp(r'[/?=]'), '_')}');
      }
    }
    // ignore: avoid_print
    print('Da mo $opened trang');
    expect(problems, isEmpty, reason: problems.join('\n'));
    await auth.logout();
    await tester.pump(const Duration(seconds: 1));
  }, timeout: const Timeout(Duration(minutes: 10)));
}
