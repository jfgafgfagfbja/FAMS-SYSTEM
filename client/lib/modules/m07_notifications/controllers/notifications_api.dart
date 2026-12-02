// API client for MOD-07 notification inbox.
import 'package:fams_app/core/api_client.dart';

class NotificationsApi {
  const NotificationsApi(this._c);
  final ApiClient _c;

  Future<dynamic> list({Map<String, dynamic>? query}) => _c.get('/notifications', query: query);
  Future<dynamic> unreadCount() => _c.get('/notifications/unread-count');
  Future<dynamic> readAll() => _c.post('/notifications/read-all');
  Future<dynamic> read(Object id) => _c.post('/notifications/$id/read');
}
