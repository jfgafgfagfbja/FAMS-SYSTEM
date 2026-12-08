import 'dart:async';

import 'package:flutter/foundation.dart';

import 'config.dart';
import 'packet.dart';
import 'socket_client.dart';
import 'token_storage.dart';

/// Loi bao cho nguoi dung. [code] la ma loi server gui ve (xem [ErrorCode]), null khi loi duong truyen.
class ApiException implements Exception {
  ApiException(this.message, {this.code});

  final String message;
  final String? code;

  @override
  String toString() => message;
}

/// Ma loi trong goi tin tra loi (server/app/core/exceptions.py).
abstract final class ErrorCode {
  static const badRequest = 'bad_request';
  static const unauthorized = 'unauthorized';
  static const notFound = 'not_found';
  static const conflict = 'conflict';
  static const tooManyRequests = 'too_many_requests';
}

/// 1 tep gui kem lenh.
class UploadFile {
  const UploadFile(this.field, this.bytes, this.filename);

  final String field;
  final Uint8List bytes;
  final String filename;
}

/// Ket qua trang danh sach co phan trang (tong so ban ghi lay tu truong "tong_so" cua goi tin).
class PageResult<T> {
  const PageResult(this.items, this.total);

  final List<T> items;
  final int total;
}

/// Cua duy nhat de giao dien noi chuyen voi server: tu noi socket khi can, tu khoi phuc dang nhap
/// sau khi rot mang, doi goi tin tra loi thanh du lieu hoac [ApiException].
class ApiClient {
  ApiClient({required this.storage});

  final TokenStorage storage;
  final SocketClient _socket = SocketClient();
  ServerAddress _server = AppConfig.defaultServer();
  String? _accessToken;
  String? _refreshToken;

  /// Ket noi hien tai da gan voi nguoi dang dang nhap chua (moi ket noi moi phai gan lai).
  bool _authenticated = false;
  Future<void>? _resuming;

  /// Goi khi phien dang nhap khong khoi phuc duoc - AuthController dua ve man dang nhap.
  VoidCallback? onSessionExpired;

  ValueListenable<LinkInfo> get link => _socket.link;
  ServerAddress get server => _server;
  bool get hasSession => _accessToken != null;

  Future<void> init() async {
    final saved = await storage.read(TokenStorage.serverAddressKey);
    _server = ServerAddress.tryParse(saved ?? '') ?? AppConfig.defaultServer();
    _accessToken = await storage.read(TokenStorage.accessTokenKey);
    _refreshToken = await storage.read(TokenStorage.refreshTokenKey);
  }

  /// Doi may chu: dong ket noi cu, lan gui sau noi toi dia chi moi.
  Future<void> setServer(ServerAddress server) async {
    _socket.close();
    _server = server;
    await storage.write(TokenStorage.serverAddressKey, '$server');
  }

  /// Noi socket va hoi server con song khong.
  Future<void> checkConnection() => send('KIEM_TRA_KET_NOI', public: true);

  // ---------------- Gui lenh ----------------

  /// Gui [command] kem du lieu / tep, tra ve "du_lieu" cua goi tin tra loi.
  /// [public]: lenh dung duoc khi chua dang nhap.
  Future<dynamic> send(String command,
          {Map<String, dynamic>? data, List<UploadFile> files = const [], bool public = false}) async =>
      (await _exchange(command, data, files, public)).text['du_lieu'];

  /// Lenh tra ve danh sach co phan trang; o loc de trong khong gui len server.
  Future<PageResult<Map<String, dynamic>>> sendPage(String command, {Map<String, dynamic>? data}) async {
    final text = (await _exchange(command, withoutEmpty(data), const [], false)).text;
    final items = (text['du_lieu'] as List<dynamic>).cast<Map<String, dynamic>>();
    return PageResult(items, text['tong_so'] as int? ?? items.length);
  }

  /// Lenh tra ve mot tep (anh bang chung, tep Excel...).
  Future<Uint8List> sendForFile(String command, {Map<String, dynamic>? data}) async =>
      (await _exchange(command, data, const [], false)).files.single.bytes;

  /// Bo cac o loc de trong. Chi dung cho lenh tra cuu: voi lenh sua, null la "xoa trong truong nay".
  static Map<String, dynamic> withoutEmpty(Map<String, dynamic>? filters) =>
      {for (final e in (filters ?? const <String, dynamic>{}).entries) if (e.value != null && e.value != '') e.key: e.value};

  Future<Packet> _exchange(String command, Map<String, dynamic>? data, List<UploadFile> files, bool public) async {
    try {
      if (!_socket.isConnected) _authenticated = false;
      await _socket.connect(_server);
      if (!public && !_authenticated && _accessToken != null) await _resume();
      var reply = await _request(command, data, files);
      if (!public && _accessToken != null && reply.text['ma_loi'] == ErrorCode.unauthorized) {
        // Token het han giua chung: doi token moi roi gui lai dung mot lan.
        _authenticated = false;
        await _resume();
        reply = await _request(command, data, files);
      }
      return _checked(reply);
    } on LinkException catch (e) {
      throw ApiException(e.message);
    }
  }

  Future<Packet> _request(String command, Map<String, dynamic>? data, List<UploadFile> files) => _socket.send(
        command,
        data: data,
        files: [for (final f in files) PacketFile(f.filename, f.bytes)],
      );

  Packet _checked(Packet reply) {
    if (reply.text['trang_thai'] == 'OK') return reply;
    throw ApiException(reply.text['thong_bao'] as String? ?? 'Máy chủ báo lỗi.', code: reply.text['ma_loi'] as String?);
  }

  // ---------------- Phien dang nhap ----------------

  /// Gan ket noi moi voi nguoi dang dang nhap: dung access token, het han thi doi bang refresh token.
  /// Nhieu lenh cung cho thi chi khoi phuc mot lan.
  Future<void> _resume() => _resuming ??= _doResume().whenComplete(() => _resuming = null);

  Future<void> _doResume() async {
    if (_authenticated) return;
    var reply = await _request('KHOI_PHUC_PHIEN', {'access_token': _accessToken}, const []);
    if (reply.text['ma_loi'] == ErrorCode.unauthorized && _refreshToken != null) {
      reply = await _request('LAM_MOI_PHIEN', {'refresh_token': _refreshToken}, const []);
      if (reply.text['trang_thai'] == 'OK') await _saveTokens(reply);
    }
    if (reply.text['ma_loi'] == ErrorCode.unauthorized) {
      await clearSession();
      onSessionExpired?.call();
      throw ApiException('Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.', code: ErrorCode.unauthorized);
    }
    _checked(reply);
    _authenticated = true;
  }

  Future<void> _saveTokens(Packet reply) async {
    final token = reply.text['du_lieu'] as Map<String, dynamic>;
    _accessToken = token['access_token'] as String?;
    _refreshToken = (token['refresh_token'] as String?) ?? _refreshToken;
    await storage.write(TokenStorage.accessTokenKey, _accessToken);
    await storage.write(TokenStorage.refreshTokenKey, _refreshToken);
  }

  Future<void> clearSession() async {
    _accessToken = null;
    _refreshToken = null;
    _authenticated = false;
    await storage.write(TokenStorage.accessTokenKey, null);
    await storage.write(TokenStorage.refreshTokenKey, null);
  }

  Future<void> login(String email, String password) async {
    await _saveTokens(await _exchange('DANG_NHAP', {'email': email, 'password': password}, const [], true));
    _authenticated = true;
  }

  /// Doi mat khau cua nguoi dang dang nhap. Server thu hoi moi phien cu va tra ve token moi
  /// cho chinh phien nay - phai luu ngay, neu khong lan goi sau se bi dang xuat.
  Future<void> changePassword(String currentPassword, String newPassword) async => _saveTokens(await _exchange(
      'DOI_MAT_KHAU', {'current_password': currentPassword, 'new_password': newPassword}, const [], false));

  Future<void> logout() async {
    try {
      await send('DANG_XUAT', data: {'refresh_token': _refreshToken});
    } catch (_) {
      // Token het han / mat mang - van xoa phien cuc bo.
    }
    await clearSession();
  }

  // ---------------- Anh bang chung ----------------

  static const _maxCachedImages = 100;
  final Map<String, Future<Uint8List>> _images = {};

  /// Tai anh bang chung qua socket. [path] la duong dan co chu ky server gui kem du lieu diem danh.
  Future<Uint8List> loadImage(String path) => _images.putIfAbsent(path, () {
        if (_images.length >= _maxCachedImages) _images.remove(_images.keys.first);
        final image = sendForFile('TAI_ANH', data: {'path': path});
        // Loi thi bo khoi bo nho dem de lan sau tai lai.
        image.then<void>((_) {}, onError: (Object _) {
          _images.remove(path);
        });
        return image;
      });

  // ---------------- Chuc nang chua chuyen sang socket ----------------
  // Cac mo-dun cu con goi theo duong dan HTTP. Chuyen mo-dun nao thi doi loi goi sang send() /
  // sendPage() / sendForFile(); khi khong con ai goi thi xoa ca nhom ham nay.

  Future<dynamic> get(String path, {Map<String, dynamic>? query}) => _notMigrated(path);
  Future<PageResult<Map<String, dynamic>>> getPage(String path, {Map<String, dynamic>? query}) => _notMigrated(path);
  Future<dynamic> post(String path, {Object? data}) => _notMigrated(path);
  Future<dynamic> patch(String path, {Object? data}) => _notMigrated(path);
  Future<dynamic> delete(String path) => _notMigrated(path);
  Future<dynamic> postMultipart(String path, {Map<String, Object?> fields = const {}, required List<UploadFile> files}) =>
      _notMigrated(path);
  Future<Uint8List> getBytes(String path, {Map<String, dynamic>? query}) => _notMigrated(path);

  Future<Never> _notMigrated(String path) async =>
      throw ApiException('Chức năng này chưa được chuyển sang kết nối socket ($path).');
}
