import 'dart:convert';
import 'dart:typed_data';

/// Goi tin trao doi voi server qua socket TCP - cung dinh dang voi server/app/socket_server/packet.py:
///
///     "FAMS" (4 byte) | do dai chuoi N (4 byte) | do dai tep M (4 byte) | chuoi JSON (N) | cac tep (M)
///
/// So nguyen khong dau, byte cao truoc. Ten va kich thuoc tung tep ghi trong chuoi, truong "tep".
class Packet {
  const Packet(this.text, [this.files = const []]);

  final Map<String, dynamic> text;
  final List<PacketFile> files;

  static const headerBytes = 12;
  static const maxTextBytes = 8 * 1024 * 1024;
  static const maxFileBytes = 32 * 1024 * 1024;
  static const _magic = [0x46, 0x41, 0x4D, 0x53]; // "FAMS"

  Uint8List encode() {
    final described = files.isEmpty
        ? text
        : {
            ...text,
            'tep': [for (final f in files) {'ten': f.name, 'kich_thuoc': f.bytes.length}],
          };
    final body = utf8.encode(jsonEncode(described));
    final fileBytes = files.fold<int>(0, (sum, f) => sum + f.bytes.length);
    if (body.length > maxTextBytes || fileBytes > maxFileBytes) {
      throw const PacketException('Dữ liệu gửi đi vượt quá kích thước cho phép');
    }
    final header = ByteData(headerBytes)
      ..setUint32(4, body.length)
      ..setUint32(8, fileBytes);
    for (var i = 0; i < _magic.length; i++) {
      header.setUint8(i, _magic[i]);
    }
    final out = BytesBuilder(copy: false)
      ..add(header.buffer.asUint8List())
      ..add(body);
    for (final f in files) {
      out.add(f.bytes);
    }
    return out.takeBytes();
  }
}

class PacketFile {
  const PacketFile(this.name, this.bytes);

  final String name;
  final Uint8List bytes;
}

/// Dong byte nhan duoc khong dung dinh dang - phai dong ket noi.
class PacketException implements Exception {
  const PacketException(this.message);

  final String message;

  @override
  String toString() => message;
}

/// Ghep cac manh byte TCP gui toi thanh tung goi tin: mot manh co the chi la nua goi, hoac chua
/// nhieu goi dinh lien nhau.
class PacketDecoder {
  final BytesBuilder _pending = BytesBuilder();

  /// So byte can co moi doc tiep duoc (phan dau, roi ca goi) - khong gop lai sau tung manh nho.
  int _need = Packet.headerBytes;

  List<Packet> add(List<int> chunk) {
    _pending.add(chunk);
    if (_pending.length < _need) return const [];
    final data = _pending.takeBytes();
    final packets = <Packet>[];
    var offset = 0;
    _need = Packet.headerBytes;
    while (data.length - offset >= Packet.headerBytes) {
      for (var i = 0; i < 4; i++) {
        if (data[offset + i] != Packet._magic[i]) throw const PacketException('Máy chủ này không phải server FAMS');
      }
      final header = ByteData.sublistView(data, offset, offset + Packet.headerBytes);
      final textLength = header.getUint32(4);
      final fileLength = header.getUint32(8);
      if (textLength > Packet.maxTextBytes || fileLength > Packet.maxFileBytes) {
        throw const PacketException('Gói tin nhận được vượt quá kích thước cho phép');
      }
      final size = Packet.headerBytes + textLength + fileLength;
      if (data.length - offset < size) {
        _need = size;
        break;
      }
      packets.add(_parse(data, offset + Packet.headerBytes, textLength, offset + size));
      offset += size;
    }
    _pending.add(Uint8List.sublistView(data, offset));
    return packets;
  }

  static Packet _parse(Uint8List data, int start, int textLength, int end) {
    try {
      final text = jsonDecode(utf8.decode(Uint8List.sublistView(data, start, start + textLength))) as Map<String, dynamic>;
      final files = <PacketFile>[];
      var at = start + textLength;
      for (final item in (text['tep'] as List<dynamic>? ?? const []).cast<Map<String, dynamic>>()) {
        final size = item['kich_thuoc'] as int;
        files.add(PacketFile(item['ten'] as String, Uint8List.fromList(Uint8List.sublistView(data, at, at + size))));
        at += size;
      }
      if (at != end) throw const FormatException();
      return Packet(text, files);
    } on PacketException {
      rethrow;
    } catch (_) {
      throw const PacketException('Gói tin nhận được không đúng định dạng');
    }
  }
}
