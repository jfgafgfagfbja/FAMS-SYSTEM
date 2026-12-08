import 'dart:io';
import 'dart:typed_data';

import 'package:fams_app/core/api_client.dart';
import 'package:fams_app/core/config.dart';
import 'package:fams_app/core/packet.dart';
import 'package:fams_app/core/socket_client.dart';
import 'package:fams_app/core/token_storage.dart';
import 'package:flutter_test/flutter_test.dart';

class _MemoryStorage extends TokenStorage {
  final values = <String, String?>{};

  @override
  Future<String?> read(String key) async => values[key];

  @override
  Future<void> write(String key, String? value) async => values[key] = value;
}

typedef _Answer = Object? Function(Packet request);

/// Server TCP gia trong tien trinh test: tra loi theo ham [answer], ghi lai cac lenh nhan duoc.
/// [answer] tra ve Map = goi tin tra loi (tu them "ma"), Packet = tra nguyen goi, null = im lang.
class _FakeServer {
  _FakeServer._(this._listener);

  static Future<_FakeServer> start() async {
    final server = _FakeServer._(await ServerSocket.bind(InternetAddress.loopbackIPv4, 0));
    server._listener.listen(server._serve);
    return server;
  }

  final ServerSocket _listener;
  final clients = <Socket>[];
  final commands = <String>[];
  _Answer answer = (_) => {'trang_thai': 'OK', 'du_lieu': null};

  ServerAddress get address => ServerAddress('127.0.0.1', _listener.port);

  void _serve(Socket socket) {
    clients.add(socket);
    final decoder = PacketDecoder();
    socket.listen((chunk) {
      for (final request in decoder.add(chunk)) {
        commands.add(request.text['lenh'] as String);
        final reply = answer(request);
        if (reply is Packet) socket.add(Packet({'ma': request.text['ma'], ...reply.text}, reply.files).encode());
        if (reply is Map<String, dynamic>) socket.add(Packet({'ma': request.text['ma'], ...reply}).encode());
      }
    }, onError: (Object _) {}, cancelOnError: true);
  }

  void dropClients() {
    for (final c in clients) {
      c.destroy();
    }
    clients.clear();
  }

  Future<void> stop() async {
    dropClients();
    await _listener.close();
  }
}

Map<String, dynamic> _ok([Object? data]) => {'trang_thai': 'OK', 'du_lieu': data};
Map<String, dynamic> _error(String code) => {'trang_thai': 'LOI', 'ma_loi': code, 'thong_bao': 'Loi $code'};
Map<String, dynamic> _token(String name) => _ok({'access_token': 'a-$name', 'refresh_token': 'r-$name'});

void main() {
  group('PacketDecoder', () {
    final file = PacketFile('a.jpg', Uint8List.fromList(List.generate(1000, (i) => i % 256)));

    test('ghep dung khi byte den tung cai mot', () {
      final decoder = PacketDecoder();
      final got = [for (final b in Packet({'ten': 'Nguyễn Ánh'}, [file]).encode()) ...decoder.add([b])];
      expect(got.single.text['ten'], 'Nguyễn Ánh');
      expect(got.single.files.single.bytes, file.bytes);
    });

    test('tach dung khi nhieu goi dinh lien nhau', () {
      final decoder = PacketDecoder();
      final bytes = [...const Packet({'ma': 1}).encode(), ...Packet(const {'ma': 2}, [file]).encode(), ...const Packet({'ma': 3}).encode()];
      final got = [...decoder.add(bytes.sublist(0, 700)), ...decoder.add(bytes.sublist(700))];
      expect(got.map((p) => p.text['ma']), [1, 2, 3]);
    });

    test('bao loi khi ben kia khong phai server FAMS', () {
      expect(() => PacketDecoder().add('HTTP/1.1 400 Bad Request'.codeUnits), throwsA(isA<PacketException>()));
    });
  });

  group('ApiClient qua socket that', () {
    late _FakeServer server;
    late _MemoryStorage storage;
    late ApiClient api;

    setUp(() async {
      server = await _FakeServer.start();
      storage = _MemoryStorage();
      api = ApiClient(storage: storage);
      await api.setServer(server.address);
    });

    tearDown(() => server.stop());

    test('hien dia chi socket hai dau khi da ket noi', () async {
      expect(api.link.value.state, LinkState.disconnected);
      await api.checkConnection();
      expect(api.link.value.remote, '${server.address}');
      expect(api.link.value.local, '127.0.0.1:${server.clients.single.remotePort}');
    });

    test('gui tep kem lenh, nhan tep tra ve', () async {
      late Packet received;
      server.answer = (r) {
        received = r;
        return Packet(_ok(), [PacketFile('b.jpg', Uint8List.fromList([9, 8, 7]))]);
      };
      await api.send('NHAN_DIEN', data: {'session_id': 5, 'ghi_chu': null}, files: [UploadFile('frame', Uint8List.fromList([1, 2]), 'f.jpg')], public: true);
      expect(received.text['du_lieu'], {'session_id': 5, 'ghi_chu': null});
      expect(received.files.single.name, 'f.jpg');
      expect(received.files.single.bytes, [1, 2]);
      expect(await api.sendForFile('TAI_ANH'), [9, 8, 7]);
    });

    test('danh sach phan trang: bo o loc trong, doc tong so ban ghi', () async {
      server.answer = (r) => {..._ok([r.text['du_lieu']]), 'tong_so': 41};
      final page = await api.sendPage('DANH_SACH_PHIEN', data: {'q': '', 'class_id': null, 'limit': 20});
      expect((page.total, page.items.single['limit'], page.items.single.length), (41, 20, 1));
    });

    test('nhieu lenh cung luc dung chung mot ket noi, ghep dung cau tra loi', () async {
      server.answer = (r) => _ok((r.text['du_lieu'] as Map)['so']);
      final results = await Future.wait([for (var i = 1; i <= 30; i++) api.send('X', data: {'so': i}, public: true)]);
      expect(results, [for (var i = 1; i <= 30; i++) i]);
      expect(server.clients, hasLength(1));
    });

    test('loi nghiep vu thanh ApiException co ma loi, ket noi van dung duoc', () async {
      server.answer = (_) => _error(ErrorCode.notFound);
      await expectLater(api.send('X', public: true), throwsA(isA<ApiException>().having((e) => e.code, 'code', ErrorCode.notFound)));
      server.answer = (_) => _ok(1);
      expect(await api.send('X', public: true), 1);
    });

    test('rot mang: bao loi lenh dang cho, lan sau tu noi lai va khoi phuc dang nhap', () async {
      server.answer = (r) => r.text['lenh'] == 'DANG_NHAP' ? _token('1') : _ok();
      await api.login('gv', 'mk');
      expect(storage.values[TokenStorage.accessTokenKey], 'a-1');

      server.answer = (_) => null;
      final waiting = expectLater(api.send('DONG_PHIEN'), throwsA(isA<ApiException>().having((e) => e.code, 'code', isNull)));
      await Future<void>.delayed(const Duration(milliseconds: 100));
      server.dropClients();
      await waiting;
      expect(api.link.value.isConnected, isFalse);

      server.commands.clear();
      server.answer = (r) => _ok(r.text['du_lieu']);
      await Future.wait([api.send('A'), api.send('B')]);
      expect(server.commands, ['KHOI_PHUC_PHIEN', 'A', 'B']);
    });

    test('token het han giua chung: doi token roi gui lai lenh dung mot lan', () async {
      server.answer = (_) => _token('1');
      await api.login('gv', 'mk');
      server.commands.clear();
      var renewed = false;
      server.answer = (r) => switch (r.text['lenh']) {
            'LAM_MOI_PHIEN' => () {
                renewed = true;
                return _token('2');
              }(),
            'XEM_PHIEN' when renewed => _ok('du lieu'),
            _ => _error(ErrorCode.unauthorized),
          };
      expect(await api.send('XEM_PHIEN'), 'du lieu');
      expect(server.commands, ['XEM_PHIEN', 'KHOI_PHUC_PHIEN', 'LAM_MOI_PHIEN', 'XEM_PHIEN']);
      expect(storage.values[TokenStorage.refreshTokenKey], 'r-2');
    });

    test('phien bi thu hoi han: xoa token va dua ve man dang nhap', () async {
      server.answer = (_) => _token('1');
      await api.login('gv', 'mk');
      var expired = 0;
      api.onSessionExpired = () => expired++;
      server.answer = (_) => _error(ErrorCode.unauthorized);
      await expectLater(api.send('XEM_PHIEN'), throwsA(isA<ApiException>()));
      expect((expired, api.hasSession, storage.values[TokenStorage.accessTokenKey]), (1, false, null));
    });

    test('sai mat khau khong bi hieu nham la het phien', () async {
      api.onSessionExpired = () => fail('khong duoc goi');
      server.answer = (_) => _error(ErrorCode.unauthorized);
      await expectLater(api.login('gv', 'sai'), throwsA(isA<ApiException>()));
      expect(server.commands, ['DANG_NHAP']);
    });

    test('server khong chay: thong bao ro dia chi', () async {
      await server.stop();
      await expectLater(api.checkConnection(), throwsA(isA<ApiException>().having((e) => e.message, 'message', contains('${server.address}'))));
      expect(api.link.value.state, LinkState.disconnected);
    });

    test('anh bang chung chi tai mot lan, loi thi tai lai duoc', () async {
      server.answer = (_) => _error(ErrorCode.notFound);
      await expectLater(api.loadImage('/evidence/1/a.jpg'), throwsA(isA<ApiException>()));
      server.answer = (_) => Packet(_ok(), [PacketFile('a.jpg', Uint8List.fromList([1]))]);
      server.commands.clear();
      expect([await api.loadImage('/evidence/1/a.jpg'), await api.loadImage('/evidence/1/a.jpg')], [[1], [1]]);
      expect(server.commands, ['TAI_ANH']);
    });

    test('mo-dun chua chuyen bao ro thay vi goi HTTP', () async {
      await expectLater(api.get('/units'), throwsA(isA<ApiException>().having((e) => e.message, 'message', contains('/units'))));
      expect(server.commands, isEmpty);
    });
  });
}
