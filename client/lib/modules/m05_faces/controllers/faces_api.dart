// API controller MOD-05: dang ky, duyet va xoa du lieu khuon mat.
import '../../../core/api_client.dart';

class FacesApi {
  const FacesApi(this._c);
  final ApiClient _c;

  Future<dynamic> enroll(Object studentId,
          {Map<String, Object?> fields = const {}, required List<UploadFile> files}) =>
      _c.postMultipart('/faces/enroll/$studentId', fields: fields, files: files);
  Future<dynamic> mine() => _c.get('/faces/mine');
  Future<dynamic> deleteMine() => _c.delete('/faces/mine');
  Future<dynamic> acknowledge(Object id) => _c.post('/faces/mine/$id/acknowledge');
  Future<dynamic> pending() => _c.get('/faces/pending');
  Future<dynamic> approve(Object id) => _c.patch('/faces/$id/approve');
  Future<dynamic> reject(Object id, {Object? data}) => _c.patch('/faces/$id/reject', data: data);
}
