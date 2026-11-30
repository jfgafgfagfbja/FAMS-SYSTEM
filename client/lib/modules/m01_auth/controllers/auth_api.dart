/// MOD-01 Xac thuc: cac endpoint /auth/* goi qua `api.auth` (khai bao getter trong lib/api/api.dart).
library;

import '../../../core/api_client.dart';

/// Dang nhap, dang xuat, doi mat khau (luu token) nam o ApiClient; o day la cac endpoint con lai.
class AuthApi {
  const AuthApi(this._c);
  final ApiClient _c;

  Future<dynamic> me() => _c.get('/auth/me');
  Future<dynamic> forgotPassword({Object? data}) => _c.post('/auth/forgot-password', data: data);
  Future<dynamic> resetPassword({Object? data}) => _c.post('/auth/reset-password', data: data);
}
