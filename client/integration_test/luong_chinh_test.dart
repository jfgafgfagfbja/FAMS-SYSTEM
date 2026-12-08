import 'dart:io';
import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:camera_platform_interface/camera_platform_interface.dart';
import 'package:fams_app/core/token_storage.dart';
import 'package:fams_app/main.dart' as app;
import 'package:file_picker_platform_interface/file_picker_platform_interface.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';

/// Luong chinh tren ung dung Windows THAT, noi socket toi server THAT (co mo hinh nhan dien):
/// dang nhap -> mo phien -> gui tep anh -> server nhan dien -> dong phien.
///
/// Can server dang chay va da chay server/tools/chuan_bi_demo.py --anh ... Vi du:
///   flutter test integration_test -d windows --dart-define=FAMS_SERVER=127.0.0.1:9999
///       --dart-define=ANH_LOP=D:/anh/lop_hoc.jpg --dart-define=THU_MUC_ANH=D:/anh/chup
const _photoPath = String.fromEnvironment('ANH_LOP');
const _shotDir = String.fromEnvironment('THU_MUC_ANH');

/// May khong co webcam - test khong bat camera cua nguoi dung.
class _NoCamera extends CameraPlatform {
  @override
  Future<List<CameraDescription>> availableCameras() async => const [];
}

base class _Photo extends PlatformFile {
  final _file = File(_photoPath);

  @override
  String get name => _file.uri.pathSegments.last;
  @override
  Uri get uri => _file.uri;
  @override
  Future<Uint8List> readAsBytes() => _file.readAsBytes();
  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class _PhotoPicker extends FilePickerPlatform {
  @override
  Future<PlatformFile?> pickFile({
    String? dialogTitle,
    String? initialDirectory,
    FileType type = FileType.any,
    List<String>? allowedExtensions,
    Function(FilePickerStatus)? onFileLoading,
    int compressionQuality = 0,
    AndroidOptions androidOptions = const AndroidOptions(),
    DarwinOptions darwinOptions = const DarwinOptions(),
    WindowsOptions windowsOptions = const WindowsOptions(),
    LinuxOptions linuxOptions = const LinuxOptions(),
    WebOptions webOptions = const WebOptions(),
  }) async =>
      _Photo();
}

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  Future<void> waitFor(WidgetTester tester, Finder finder, {int seconds = 30}) async {
    for (var i = 0; i < seconds * 10; i++) {
      await tester.pump(const Duration(milliseconds: 100));
      if (finder.evaluate().isNotEmpty) return;
    }
    fail('Khong thay $finder sau $seconds giay');
  }

  Future<void> shot(WidgetTester tester, String name) async {
    if (_shotDir.isEmpty) return;
    await tester.pump(const Duration(milliseconds: 600));
    final view = tester.binding.renderViews.first;
    final layer = view.debugLayer! as OffsetLayer;
    final image = await layer.toImage(view.paintBounds);
    final png = await image.toByteData(format: ui.ImageByteFormat.png);
    File('$_shotDir/$name.png').writeAsBytesSync(png!.buffer.asUint8List());
  }

  testWidgets('luong chinh qua socket TCP', (tester) async {
    CameraPlatform.instance = _NoCamera();
    FilePickerPlatform.instance = _PhotoPicker();
    // Bo phien luu tu lan chay truoc, neu khong ung dung tu khoi phuc dang nhap.
    for (final key in [TokenStorage.accessTokenKey, TokenStorage.refreshTokenKey, TokenStorage.serverAddressKey]) {
      await TokenStorage().write(key, null);
    }
    await TokenStorage().write(TokenStorage.themeModeKey, 'light'); // anh chup nen sang, in bao cao ro hon
    await app.main();

    // 1. Dang nhap
    await waitFor(tester, find.text('Đã kết nối'));
    await tester.enterText(find.widgetWithText(TextFormField, 'Email'), 'gv01@fams.edu.vn');
    await tester.enterText(find.widgetWithText(TextFormField, 'Mật khẩu'), 'gv123');
    await shot(tester, '1_dang_nhap');
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));

    // 2. Mo phien
    final open = find.widgetWithText(FilledButton, 'Mở phiên');
    await waitFor(tester, open);
    await shot(tester, '2_trang_chu');
    await tester.ensureVisible(open.last);
    await tester.tap(open.last);

    // 3. Gui tep anh, server nhan dien va tra ket qua
    final send = find.text('Gửi ảnh từ tệp');
    await waitFor(tester, send);
    await tester.ensureVisible(send);
    await tester.tap(send);
    await waitFor(tester, find.textContaining('Có mặt 1/2'));
    expect(find.textContaining('✓ Tran Thi Sinh'), findsOneWidget);
    await shot(tester, '3_nhan_dien');

    // 4. Dong phien
    final close = find.widgetWithText(FilledButton, 'Đóng phiên');
    await tester.ensureVisible(close);
    await tester.tap(close);
    await waitFor(tester, find.text('Đóng phiên điểm danh?'));
    await tester.tap(find.widgetWithText(FilledButton, 'Đóng phiên').last);
    await waitFor(tester, find.text('Đã đóng phiên điểm danh'));
    expect(find.text('Có mặt: 1'), findsOneWidget);
    expect(find.text('Vắng: 1'), findsOneWidget);
    await shot(tester, '4_dong_phien');
    await tester.tap(find.text('Xem chi tiết'));
    await waitFor(tester, find.byType(Image)); // anh bang chung tai qua socket
    await shot(tester, '5_ket_qua');

    await tester.tap(find.byTooltip('Tài khoản'));
    await tester.pump(const Duration(seconds: 1)); // menu mo xong moi bam duoc
    await tester.tap(find.text('Đăng xuất'));
    await waitFor(tester, find.text('Bạn muốn đăng xuất khỏi FAMS?'));
    await tester.pump(const Duration(seconds: 1));
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng xuất'));
    await waitFor(tester, find.widgetWithText(FilledButton, 'Đăng nhập'));
    await TokenStorage().write(TokenStorage.themeModeKey, null);
  });
}
