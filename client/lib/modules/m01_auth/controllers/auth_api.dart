/// MOD-01 Xac thuc: cac lenh socket goi qua `api.auth` (khai bao getter trong lib/api/api.dart).
library;

import '../../../core/api_client.dart';

/// Dang nhap, dang xuat, doi mat khau (luu token) nam o ApiClient; o day la cac lenh con lai.
class AuthApi {
  const AuthApi(this._c);
  final ApiClient _c;

  Future<dynamic> me() => _c.send('THONG_TIN_TAI_KHOAN');
  Future<dynamic> forgotPassword({Map<String, dynamic>? data}) => _c.send('QUEN_MAT_KHAU', data: data, public: true);
  Future<dynamic> resetPassword({Map<String, dynamic>? data}) => _c.send('DAT_LAI_MAT_KHAU', data: data, public: true);
}
