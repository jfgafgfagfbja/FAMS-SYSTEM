/// MOD-09 Nhat ky he thong.
library;

import '../../../core/api_client.dart';

class AuditLogsApi {
  const AuditLogsApi(this._c);
  final ApiClient _c;

  Future<PageResult<Map<String, dynamic>>> page({Map<String, dynamic>? query}) =>
      _c.sendPage('NHAT_KY_HE_THONG', data: query);
}
