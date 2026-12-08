/// MOD-05 Khuon mat: dang ky anh, P.CTSV duyet, sinh vien tu quan ly du lieu cua minh.
library;

import '../../../core/api_client.dart';

class FacesApi {
  const FacesApi(this._c);
  final ApiClient _c;

  /// Gui mot hoac nhieu tep anh; anh dat thi cho P.CTSV duyet.
  Future<dynamic> enroll(Object studentId, {required List<UploadFile> files}) =>
      _c.send('DANG_KY_KHUON_MAT', data: {'student_id': studentId}, files: files);
  Future<dynamic> mine() => _c.send('KHUON_MAT_CUA_TOI');
  Future<dynamic> deleteMine() => _c.send('XOA_KHUON_MAT_CUA_TOI');

  /// SV xac nhan da nhan ket qua duyet (duyet / tu choi kem ly do) cua mot anh khuon mat.
  Future<dynamic> acknowledge(Object id) => _c.send('XAC_NHAN_KET_QUA_KHUON_MAT', data: {'embedding_id': id});
  Future<dynamic> pending() => _c.send('KHUON_MAT_CHO_DUYET');
  Future<dynamic> approve(Object id) => _c.send('DUYET_KHUON_MAT', data: {'embedding_id': id});
  Future<dynamic> reject(Object id, {Map<String, dynamic>? data}) =>
      _c.send('TU_CHOI_KHUON_MAT', data: {...?data, 'embedding_id': id});
}
