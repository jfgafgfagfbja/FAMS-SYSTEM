import 'dart:async';

import 'package:camera_platform_interface/camera_platform_interface.dart';
import 'package:fams_app/modules/m05_faces/views/camera_capture.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

/// Webcam gia cu xu nhu camera_windows: mo mat mot luc, va KHONG cho mo lan hai khi lan truoc chua dong.
class _OneWebcam extends CameraPlatform {
  final open = <int>{};
  int _lastId = 0;
  bool busy = false;

  @override
  Future<List<CameraDescription>> availableCameras() async =>
      const [CameraDescription(name: 'webcam', lensDirection: CameraLensDirection.front, sensorOrientation: 0)];

  @override
  Future<int> createCameraWithSettings(CameraDescription description, MediaSettings settings) async {
    if (open.isNotEmpty) throw PlatformException(code: 'camera_error', message: 'Camera with given device id already exists.');
    open.add(++_lastId);
    return _lastId;
  }

  @override
  Future<void> initializeCamera(int cameraId, {ImageFormatGroup imageFormatGroup = ImageFormatGroup.unknown}) async {
    await Future<void>.delayed(const Duration(milliseconds: 30));
    if (busy) throw PlatformException(code: 'camera_error', message: 'Failed to start video preview');
    _initialized.add(CameraInitializedEvent(cameraId, 1280, 720, ExposureMode.auto, false, FocusMode.auto, false));
  }

  final _initialized = StreamController<CameraInitializedEvent>.broadcast();

  @override
  Stream<CameraInitializedEvent> onCameraInitialized(int cameraId) => _initialized.stream.where((e) => e.cameraId == cameraId);
  @override
  Stream<CameraErrorEvent> onCameraError(int cameraId) => StreamController<CameraErrorEvent>().stream;
  @override
  Stream<DeviceOrientationChangedEvent> onDeviceOrientationChanged() => const Stream.empty();
  @override
  Future<void> dispose(int cameraId) async {
    await Future<void>.delayed(const Duration(milliseconds: 10));
    open.remove(cameraId);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late _OneWebcam webcam;
  setUp(() => CameraPlatform.instance = webcam = _OneWebcam());

  test('roi trang khi webcam dang mo: webcam duoc nha, trang sau mo duoc', () async {
    final first = CameraHandle();
    final opening = first.start();
    await Future<void>.delayed(const Duration(milliseconds: 5));
    await first.dispose();
    await opening;
    expect(webcam.open, isEmpty);

    final second = CameraHandle();
    await second.start();
    expect(second.error, isNull);
    expect(second.isReady, isTrue);
    await second.dispose();
    expect(webcam.open, isEmpty);
  });

  test('chuyen trang: trang moi mo webcam khi trang cu chua kip dong', () async {
    final old = CameraHandle();
    await old.start();
    final next = CameraHandle();
    final opening = next.start();
    await Future<void>.delayed(const Duration(milliseconds: 5));
    await old.dispose();
    await opening;
    expect(next.error, isNull);
    expect(next.isReady, isTrue);
    await next.dispose();
    expect(webcam.open, isEmpty);
  });

  test('webcam dang ban: bao loi, het ban thi thu lai duoc', () async {
    webcam.busy = true;
    final handle = CameraHandle();
    await handle.start();
    expect(handle.error, isNotNull);
    expect(webcam.open, isEmpty, reason: 'mo hong thi khong duoc giu webcam');

    webcam.busy = false;
    await handle.start();
    expect(handle.error, isNull);
    expect(handle.isReady, isTrue);
    await handle.dispose();
  });
}
