import 'package:flutter/foundation.dart';

/// Dia chi socket cua server: IP (hoac ten may) + cong.
@immutable
class ServerAddress {
  const ServerAddress(this.host, this.port);

  static const defaultPort = 9999;

  final String host;
  final int port;

  /// Doc "192.168.1.10:9999" hoac "192.168.1.10" (dung cong mac dinh). null neu khong hop le.
  static ServerAddress? tryParse(String text) {
    final match = RegExp(r'^([A-Za-z0-9.-]+)(?::(\d{1,5}))?$').firstMatch(text.trim());
    if (match == null) return null;
    final port = int.parse(match[2] ?? '$defaultPort');
    return port >= 1 && port <= 65535 ? ServerAddress(match[1]!, port) : null;
  }

  @override
  String toString() => '$host:$port';

  @override
  bool operator ==(Object other) => other is ServerAddress && other.host == host && other.port == port;

  @override
  int get hashCode => Object.hash(host, port);
}

/// Thu tu uu tien: dia chi nguoi dung nhap o man hinh dang nhap (luu trong TokenStorage)
/// > --dart-define=FAMS_SERVER=192.168.1.10:9999 > cung may (Android emulator: 10.0.2.2).
class AppConfig {
  static const _defined = String.fromEnvironment('FAMS_SERVER');

  static ServerAddress defaultServer() =>
      ServerAddress.tryParse(_defined) ??
      ServerAddress(defaultTargetPlatform == TargetPlatform.android ? '10.0.2.2' : '127.0.0.1', ServerAddress.defaultPort);
}
