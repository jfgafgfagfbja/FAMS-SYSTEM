// API client for MOD-09 audit log search.
import 'package:fams_app/core/api_client.dart';

class AuditLogsApi {
  const AuditLogsApi(this._c);
  final ApiClient _c;

  Future<PageResult<Map<String, dynamic>>> page({Map<String, dynamic>? query}) =>
      _c.getPage('/audit-logs', query: query);
}
