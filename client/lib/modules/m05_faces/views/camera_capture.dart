import 'dart:async';
import 'dart:io';

import 'package:camera/camera.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

/// Khoi tao camera (uu tien camera truoc), xu ly quyen/loi, cho phep doi camera.
/// Dung chung cho tu diem danh, dang ky khuon mat va quet ca lop.
///
/// Mot webcam chi mo duoc MOT lan, ma mo mat vai giay. Vi vay ca ung dung dung chung mot hang doi: lenh
/// mo / dong chay lan luot, roi trang giua chung thi mo xong se dong ngay, va trang moi lay lai webcam
/// tu trang cu con dang dong.
class CameraHandle {
  static Future<void> _queue = Future.value();
  static CameraHandle? _holder;
  static const _openTimeout = Duration(seconds: 20);

  CameraController? controller;
  List<CameraDescription> cameras = const [];
  String? error;

  // Nho lai lua chon dang dung de mo lai dung camera sau khi app chay nen.
  CameraDescription? _lastDescription;
  ResolutionPreset _lastPreset = ResolutionPreset.medium;
  bool _preferFront = true;
  bool _suspended = false;
  bool _disposed = false;

  /// Man hinh dang dung camera ve lai khi camera mo xong, bi lay mat hoac bao loi.
  VoidCallback? onChanged;

  bool get isReady => controller?.value.isInitialized ?? false;

  bool get isFront => controller?.description.lensDirection == CameraLensDirection.front;

  Future<void> start({bool preferFront = true, ResolutionPreset preset = ResolutionPreset.medium}) async {
    error = null;
    _preferFront = preferFront;
    _lastPreset = preset;
    try {
      cameras = await availableCameras();
      if (cameras.isEmpty) {
        error = 'Không tìm thấy camera trên thiết bị.';
        return;
      }
      final wanted = preferFront ? CameraLensDirection.front : CameraLensDirection.back;
      final description = cameras.firstWhere((c) => c.lensDirection == wanted, orElse: () => cameras.first);
      await _open(description, preset);
    } on CameraException catch (e) {
      error = _describe(e);
    } catch (e) {
      error = 'Không mở được camera: $e';
    }
  }

  static Future<void> _exclusive(Future<void> Function() action) {
    final done = _queue.then((_) => action());
    _queue = done.then((_) {}, onError: (_) {});
    return done;
  }

  Future<void> _open(CameraDescription description, ResolutionPreset preset) => _exclusive(() async {
        await _holder?._release();
        if (_disposed) return; // da roi trang trong luc cho den luot
        final next = CameraController(description, preset, enableAudio: false, imageFormatGroup: ImageFormatGroup.jpeg);
        try {
          await next.initialize().timeout(_openTimeout);
        } on TimeoutException {
          unawaited(next.dispose()); // dong cung phai cho webcam tra loi - khong de ca hang doi dung theo
          throw CameraException('timeout', 'Camera không phản hồi');
        } catch (_) {
          await next.dispose();
          rethrow;
        }
        if (_disposed) return next.dispose();
        controller = next;
        _holder = this;
        _lastDescription = description;
        _lastPreset = preset;
      });

  /// Dong camera dang mo (chi goi ben trong [_exclusive]).
  Future<void> _release() async {
    if (_holder == this) _holder = null;
    final old = controller;
    controller = null;
    if (old == null) return;
    onChanged?.call(); // bo khung xem truoc truoc khi dong
    await old.dispose();
  }

  /// Nut "Thu lai" tren khung camera.
  Future<void> retry() async {
    error = null;
    onChanged?.call();
    await start(preferFront: _preferFront, preset: _lastPreset);
    onChanged?.call();
  }

  /// Tra camera lai cho he dieu hanh khi app chay nen (neu khong, luc quay lai khung
  /// xem truoc se dung hinh hoac bao camera dang ban).
  Future<void> suspend() async {
    if (controller == null) return;
    _suspended = true;
    await _exclusive(_release);
  }

  /// Mo lai dung camera vua dung truoc khi app chay nen.
  Future<void> resume() async {
    if (!_suspended) return;
    _suspended = false;
    error = null;
    try {
      final description = _lastDescription;
      if (description == null) {
        await start(preferFront: _preferFront, preset: _lastPreset);
      } else {
        await _open(description, _lastPreset);
      }
    } on CameraException catch (e) {
      error = _describe(e);
    } catch (e) {
      error = 'Không mở lại được camera: $e';
    }
  }

  Future<void> switchCamera() async {
    final current = controller?.description;
    if (current == null || cameras.length < 2) return;
    final index = cameras.indexOf(current);
    final next = cameras[(index + 1) % cameras.length];
    try {
      await _open(next, controller?.resolutionPreset ?? ResolutionPreset.medium);
    } on CameraException catch (e) {
      error = _describe(e);
    }
  }

  /// Chup mot anh. Plugin luon ghi anh ra dia (tren Windows la thu muc Pictures cua nguoi dung) nen
  /// doc xong phai xoa - khong de anh khuon mat sinh vien nam lai tren may.
  Future<Uint8List> capture() async {
    final active = controller;
    if (active == null) throw CameraException('closed', 'Camera đã đóng');
    final file = await active.takePicture();
    try {
      return await file.readAsBytes();
    } finally {
      try {
        await File(file.path).delete();
      } on FileSystemException {
        // He dieu hanh tu don thu muc tam.
      }
    }
  }

  /// Roi trang: nha camera, ke ca khi camera con dang mo do.
  Future<void> dispose() {
    _disposed = true;
    onChanged = null;
    return _exclusive(_release);
  }

  static String _describe(CameraException e) => switch (e.code) {
        'CameraAccessDenied' || 'CameraAccessDeniedWithoutPrompt' || 'CameraAccessRestricted' =>
          'Chưa cấp quyền camera. Hãy cho phép ứng dụng dùng camera trong cài đặt rồi thử lại.',
        'cameraNotFound' || 'cameraNotReadable' => 'Camera đang bận hoặc không khả dụng.',
        _ => 'Không mở được camera. Hãy đóng ứng dụng khác đang dùng camera rồi bấm Thử lại.\n(${e.description ?? e.code})',
      };
}

/// Giu camera dung nhip voi vong doi ung dung tren Android va iOS.
///
/// Khi nguoi dung chuyen sang app khac, nhan khoa may hoac nghe dien thoai, he dieu
/// hanh thu hoi camera; neu khong dong roi mo lai thi luc quay lai man hinh se dung
/// hinh (Android) hoac bao camera dang ban (iOS).
///
/// Dung: `class _XState extends State<X> with WidgetsBindingObserver, CameraLifecycleMixin`
/// va khai bao `CameraHandle get camera => _camera;`.
mixin CameraLifecycleMixin<T extends StatefulWidget> on State<T>, WidgetsBindingObserver {
  CameraHandle get camera;

  /// Goi lai sau khi camera da mo lai xong - de lop con chay tiep viec dang do.
  void onCameraResumed() {}

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    camera.onChanged = () {
      if (mounted) setState(() {});
    };
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    super.didChangeAppLifecycleState(state);
    // May ban: bam sang cua so khac (vd cua so server) khong lam mat camera nhu dien thoai.
    if (defaultTargetPlatform == TargetPlatform.windows) return;
    switch (state) {
      case AppLifecycleState.inactive:
      case AppLifecycleState.paused:
      case AppLifecycleState.hidden:
      case AppLifecycleState.detached:
        camera.suspend().then((_) {
          if (mounted) setState(() {});
        });
      case AppLifecycleState.resumed:
        camera.resume().then((_) {
          if (!mounted) return;
          setState(() {});
          onCameraResumed();
        });
    }
  }
}

/// Khung xem truoc camera co ti le dung, co huong dan dat mat.
class CameraPreviewBox extends StatelessWidget {
  const CameraPreviewBox({super.key, required this.handle, this.showFaceGuide = true, this.overlay});

  final CameraHandle handle;
  final bool showFaceGuide;
  final Widget? overlay;

  @override
  Widget build(BuildContext context) {
    final controller = handle.controller;
    if (handle.error != null) {
      return _Placeholder(icon: Icons.videocam_off_outlined, text: handle.error!, onRetry: handle.retry);
    }
    if (controller == null || !controller.value.isInitialized) {
      return const _Placeholder(icon: Icons.videocam_outlined, text: 'Đang mở camera…', loading: true);
    }
    return ClipRRect(
      borderRadius: BorderRadius.circular(14),
      child: CameraPreview(
        controller,
        child: Stack(
          fit: StackFit.expand,
          children: [
            if (showFaceGuide)
              Center(
                child: FractionallySizedBox(
                  widthFactor: 0.55,
                  heightFactor: 0.7,
                  child: DecoratedBox(
                    decoration: BoxDecoration(
                      border: Border.all(color: Colors.white.withValues(alpha: 0.8), width: 2),
                      borderRadius: const BorderRadius.all(Radius.elliptical(200, 260)),
                    ),
                  ),
                ),
              ),
            ?overlay,
          ],
        ),
      ),
    );
  }
}

class _Placeholder extends StatelessWidget {
  const _Placeholder({required this.icon, required this.text, this.loading = false, this.onRetry});

  final IconData icon;
  final String text;
  final bool loading;
  final VoidCallback? onRetry;

  @override
  Widget build(BuildContext context) {
    return AspectRatio(
      aspectRatio: defaultTargetPlatform == TargetPlatform.windows ? 16 / 9 : 3 / 4,
      child: Container(
        decoration: BoxDecoration(color: Colors.black87, borderRadius: BorderRadius.circular(14)),
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            if (loading) const CircularProgressIndicator(color: Colors.white) else Icon(icon, color: Colors.white70, size: 40),
            const SizedBox(height: 12),
            Text(text, textAlign: TextAlign.center, style: const TextStyle(color: Colors.white70)),
            if (onRetry != null) ...[
              const SizedBox(height: 12),
              FilledButton.icon(onPressed: onRetry, icon: const Icon(Icons.refresh), label: const Text('Thử lại')),
            ],
          ],
        ),
      ),
    );
  }
}
