import 'dart:async';
import 'dart:io';

import 'package:flutter/foundation.dart';

import 'config.dart';
import 'packet.dart';

enum LinkState { disconnected, connecting, connected }

/// Trang thai duong truyen de hien tren giao dien: socket client <-> socket server.
@immutable
class LinkInfo {
  const LinkInfo(this.state, {this.local, this.remote});

  final LinkState state;

  /// "IP:cong" cua socket phia client va phia server (chi co khi da ket noi).
  final String? local;
  final String? remote;

  bool get isConnected => state == LinkState.connected;
}

/// Khong ket noi duoc, rot mang hoac server khong tra loi.
class LinkException implements Exception {
  const LinkException(this.message);

  final String message;

  @override
  String toString() => message;
}

/// Mot ket noi TCP toi server FAMS: noi socket, gui goi tin, cho goi tin tra loi.
///
/// Nhieu lenh gui lien nhau dung chung mot ket noi; moi lenh mang mot so "ma" va server ghi lai so do
/// trong cau tra loi nen luon ghep dung cap.
class SocketClient {
  static const connectTimeout = Duration(seconds: 5);
  static const replyTimeout = Duration(seconds: 60);

  final ValueNotifier<LinkInfo> link = ValueNotifier(const LinkInfo(LinkState.disconnected));

  Socket? _socket;
  Future<void>? _connecting;
  int _lastId = 0;
  final Map<int, Completer<Packet>> _waiting = {};

  bool get isConnected => _socket != null;

  /// Noi toi server neu chua noi. Nhieu noi goi cung luc chi mo mot socket.
  Future<void> connect(ServerAddress server) =>
      isConnected ? Future.value() : _connecting ??= _open(server).whenComplete(() => _connecting = null);

  Future<void> _open(ServerAddress server) async {
    link.value = const LinkInfo(LinkState.connecting);
    final Socket socket;
    try {
      socket = await Socket.connect(server.host, server.port, timeout: connectTimeout);
    } on SocketException {
      link.value = const LinkInfo(LinkState.disconnected);
      throw LinkException('Không kết nối được máy chủ $server. Kiểm tra server đã chạy chưa, địa chỉ IP, cổng và tường lửa.');
    }
    socket.setOption(SocketOption.tcpNoDelay, true);
    _socket = socket;
    final decoder = PacketDecoder();
    socket.listen(
      (chunk) {
        try {
          decoder.add(chunk).forEach(_deliver);
        } on PacketException catch (e) {
          _drop(socket, e.message);
        }
      },
      onError: (Object _) => _drop(socket, 'Mất kết nối với máy chủ.'),
      onDone: () => _drop(socket, 'Máy chủ đã ngắt kết nối.'),
      cancelOnError: true,
    );
    link.value = LinkInfo(
      LinkState.connected,
      local: '${socket.address.address}:${socket.port}',
      remote: '${socket.remoteAddress.address}:${socket.remotePort}',
    );
  }

  /// Gui mot lenh tren ket noi dang mo va cho goi tin tra loi cua dung lenh do.
  Future<Packet> send(String command, {Object? data, List<PacketFile> files = const []}) {
    final socket = _socket;
    if (socket == null) throw const LinkException('Chưa kết nối máy chủ.');
    final id = ++_lastId;
    final Uint8List bytes;
    try {
      bytes = Packet({'ma': id, 'lenh': command, 'du_lieu': ?data}, files).encode();
    } on PacketException catch (e) {
      throw LinkException(e.message);
    }
    final reply = _waiting[id] = Completer<Packet>();
    socket.add(bytes);
    return reply.future.timeout(replyTimeout, onTimeout: () {
      _waiting.remove(id);
      throw const LinkException('Máy chủ không trả lời, vui lòng thử lại.');
    });
  }

  void close() {
    final socket = _socket;
    if (socket != null) _drop(socket, 'Đã ngắt kết nối.');
  }

  void _deliver(Packet packet) => _waiting.remove(packet.text['ma'])?.complete(packet);

  void _drop(Socket socket, String reason) {
    socket.destroy();
    if (!identical(socket, _socket)) return;
    _socket = null;
    link.value = const LinkInfo(LinkState.disconnected);
    final waiting = _waiting.values.toList();
    _waiting.clear();
    for (final reply in waiting) {
      reply.completeError(LinkException(reason));
    }
  }
}
