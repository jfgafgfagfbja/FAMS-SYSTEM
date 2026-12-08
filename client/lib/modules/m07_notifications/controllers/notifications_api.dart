/// MOD-07 Thong bao: hop thu cua tai khoan dang dang nhap.
library;

import '../../../core/api_client.dart';

class NotificationsApi {
  const NotificationsApi(this._c);
  final ApiClient _c;

  Future<dynamic> list({Map<String, dynamic>? query}) =>
      _c.send('DANH_SACH_THONG_BAO', data: ApiClient.withoutEmpty(query));
  Future<dynamic> unreadCount() => _c.send('SO_THONG_BAO_CHUA_DOC');
  Future<dynamic> readAll() => _c.send('DOC_TAT_CA_THONG_BAO');
  Future<dynamic> read(Object id) => _c.send('DOC_THONG_BAO', data: {'notification_id': id});
}
