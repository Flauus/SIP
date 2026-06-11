import 'package:dio/dio.dart';
import 'dio_client.dart';

class ApiService {
  static Dio get _dio => DioClient.instance;

  // ─── AUTH ─────────────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> login(String email, String password) async {
    final resp = await _dio.post('/auth/login',
        data: 'username=$email&password=$password',
        options: Options(contentType: 'application/x-www-form-urlencoded'));
    return resp.data;
  }

  static Future<Map<String, dynamic>> refreshToken(String token) async {
    final resp = await _dio.post('/auth/refresh', data: {'refresh_token': token});
    return resp.data;
  }

  static Future<Map<String, dynamic>> getMe() async {
    final resp = await _dio.get('/auth/me');
    return resp.data;
  }

  static Future<void> changePassword(String actual, String nuevo) async {
    await _dio.post('/auth/cambiar-password',
        data: {'password_actual': actual, 'password_nuevo': nuevo});
  }

  static Future<Map<String, dynamic>> register(Map<String, dynamic> data) async {
    final resp = await _dio.post('/auth/register', data: data);
    return resp.data;
  }

  // ─── FELIGRESES ────────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> getFeligreses({
    int page = 1,
    int size = 20,
    String? buscar,
    bool? activo,
  }) async {
    final resp = await _dio.get('/feligreses/', queryParameters: {
      'page': page,
      'size': size,
      if (buscar != null) 'buscar': buscar,
      if (activo != null) 'activo': activo,
    });
    return resp.data;
  }

  static Future<Map<String, dynamic>> getFeligres(int id) async {
    final resp = await _dio.get('/feligreses/$id');
    return resp.data;
  }

  static Future<Map<String, dynamic>> createFeligres(Map<String, dynamic> data) async {
    final resp = await _dio.post('/feligreses/', data: data);
    return resp.data;
  }

  static Future<Map<String, dynamic>> updateFeligres(int id, Map<String, dynamic> data) async {
    final resp = await _dio.patch('/feligreses/$id', data: data);
    return resp.data;
  }

  static Future<void> deleteFeligres(int id) async {
    await _dio.delete('/feligreses/$id');
  }

  static Future<List> getSacramentosDeFeligres(int id) async {
    final resp = await _dio.get('/feligreses/$id/sacramentos');
    return resp.data;
  }

  // ─── SACRAMENTOS ──────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> getSacramentos({
    int page = 1,
    int size = 20,
    String? tipo,
    int? feligresId,
  }) async {
    final resp = await _dio.get('/sacramentos/', queryParameters: {
      'page': page,
      'size': size,
      if (tipo != null) 'tipo': tipo,
      if (feligresId != null) 'feligres_id': feligresId,
    });
    return resp.data;
  }

  static Future<Map<String, dynamic>> createSacramento(Map<String, dynamic> data) async {
    final resp = await _dio.post('/sacramentos/', data: data);
    return resp.data;
  }

  static Future<List> getEstadisticasSacramentos() async {
    final resp = await _dio.get('/sacramentos/estadisticas/por-tipo');
    return resp.data;
  }

  static Future<Map<String, dynamic>> getCatecumenos({
    int page = 1,
    int size = 20,
    String? estado,
  }) async {
    final resp = await _dio.get('/catecumenos/', queryParameters: {
      'page': page,
      'size': size,
      if (estado != null) 'estado': estado,
    });
    return resp.data;
  }

  static Future<Map<String, dynamic>> createCatecumeno(Map<String, dynamic> data) async {
    final resp = await _dio.post('/catecumenos/', data: data);
    return resp.data;
  }

  // ─── GRUPOS ───────────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> getGrupos({
    int page = 1,
    int size = 20,
    String? tipo,
    bool? activo,
  }) async {
    final resp = await _dio.get('/grupos/', queryParameters: {
      'page': page,
      'size': size,
      if (tipo != null) 'tipo': tipo,
      if (activo != null) 'activo': activo,
    });
    return resp.data;
  }

  static Future<Map<String, dynamic>> createGrupo(Map<String, dynamic> data) async {
    final resp = await _dio.post('/grupos/', data: data);
    return resp.data;
  }

  static Future<Map<String, dynamic>> updateGrupo(int id, Map<String, dynamic> data) async {
    final resp = await _dio.patch('/grupos/$id', data: data);
    return resp.data;
  }

  static Future<List> getMiembrosGrupo(int grupoId) async {
    final resp = await _dio.get('/grupos/$grupoId/miembros');
    return resp.data;
  }

  static Future<void> agregarMiembro(int grupoId, int feligresId, String rol) async {
    await _dio.post('/grupos/$grupoId/miembros',
        data: {'grupo_id': grupoId, 'feligres_id': feligresId, 'rol_en_grupo': rol});
  }

  static Future<void> removerMiembro(int grupoId, int miembroId) async {
    await _dio.delete('/grupos/$grupoId/miembros/$miembroId');
  }

  static Future<List> getSesionesGrupo(int grupoId) async {
    final resp = await _dio.get('/grupos/$grupoId/sesiones');
    return resp.data;
  }

  static Future<Map<String, dynamic>> createSesion(int grupoId, Map<String, dynamic> data) async {
    final resp = await _dio.post('/grupos/$grupoId/sesiones', data: data);
    return resp.data;
  }

  // ─── ASISTENCIA ───────────────────────────────────────────────────────────

  static Future<List> getAsistenciaSesion(int sesionId) async {
    final resp = await _dio.get('/asistencia/sesion/$sesionId');
    return resp.data;
  }

  static Future<void> registrarAsistenciaBulk(int sesionId, List<Map<String, dynamic>> registros) async {
    await _dio.post('/asistencia/bulk', data: {
      'sesion_id': sesionId,
      'registros': registros,
    });
  }

  static Future<Map<String, dynamic>> getReporteAsistencia(int grupoId) async {
    final resp = await _dio.get('/asistencia/reporte/grupo/$grupoId');
    return resp.data;
  }

  // ─── FINANZAS ─────────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> getMovimientos({
    int page = 1,
    int size = 20,
    String? tipo,
    String? fechaDesde,
    String? fechaHasta,
  }) async {
    final resp = await _dio.get('/finanzas/movimientos', queryParameters: {
      'page': page,
      'size': size,
      if (tipo != null) 'tipo': tipo,
      if (fechaDesde != null) 'fecha_desde': fechaDesde,
      if (fechaHasta != null) 'fecha_hasta': fechaHasta,
    });
    return resp.data;
  }

  static Future<Map<String, dynamic>> createMovimiento(Map<String, dynamic> data) async {
    final resp = await _dio.post('/finanzas/movimientos', data: data);
    return resp.data;
  }

  static Future<Map<String, dynamic>> getResumenMes() async {
    final resp = await _dio.get('/finanzas/resumen/mes-actual');
    return resp.data;
  }

  static Future<Map<String, dynamic>> getResumenAnual({int? anio}) async {
    final resp = await _dio.get('/finanzas/resumen/anual',
        queryParameters: {if (anio != null) 'anio': anio});
    return resp.data;
  }

  static Future<List> getCategorias() async {
    final resp = await _dio.get('/finanzas/categorias');
    return resp.data;
  }

  // ─── INVENTARIO ───────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> getInventario({
    int page = 1,
    int size = 20,
    String? buscar,
    String? estado,
  }) async {
    final resp = await _dio.get('/inventario/items', queryParameters: {
      'page': page,
      'size': size,
      if (buscar != null) 'buscar': buscar,
      if (estado != null) 'estado': estado,
    });
    return resp.data;
  }

  static Future<Map<String, dynamic>> createItem(Map<String, dynamic> data) async {
    final resp = await _dio.post('/inventario/items', data: data);
    return resp.data;
  }

  static Future<Map<String, dynamic>> updateItem(int id, Map<String, dynamic> data) async {
    final resp = await _dio.patch('/inventario/items/$id', data: data);
    return resp.data;
  }

  static Future<Map<String, dynamic>> getEstadisticasInventario() async {
    final resp = await _dio.get('/inventario/estadisticas');
    return resp.data;
  }

  // ─── ACTAS ────────────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> getActas({
    int page = 1,
    int size = 20,
    String? buscar,
    bool? firmada,
  }) async {
    final resp = await _dio.get('/actas/', queryParameters: {
      'page': page,
      'size': size,
      if (buscar != null) 'buscar': buscar,
      if (firmada != null) 'firmada': firmada,
    });
    return resp.data;
  }

  static Future<Map<String, dynamic>> createActa(Map<String, dynamic> data) async {
    final resp = await _dio.post('/actas/', data: data);
    return resp.data;
  }

  static Future<Map<String, dynamic>> updateActa(int id, Map<String, dynamic> data) async {
    final resp = await _dio.patch('/actas/$id', data: data);
    return resp.data;
  }

  static Future<void> firmarActa(int id) async {
    await _dio.post('/actas/$id/firmar');
  }

  // ─── CONSTANCIAS ──────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> emitirConstancia(Map<String, dynamic> data) async {
    final resp = await _dio.post('/constancias/', data: data);
    return resp.data;
  }

  static Future<Map<String, dynamic>> verificarConstancia(String folio) async {
    final resp = await _dio.get('/constancias/verificar/$folio');
    return resp.data;
  }

  static Future<List<int>> descargarPdf(int constanciaId) async {
    final resp = await _dio.get('/constancias/$constanciaId/pdf',
        options: Options(responseType: ResponseType.bytes));
    return resp.data;
  }

  // ─── REPORTES ─────────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> getDashboard() async {
    final resp = await _dio.get('/reportes/dashboard');
    return resp.data;
  }

  static Future<List> getDistribucionSacramentos({int? anio}) async {
    final resp = await _dio.get('/reportes/sacramentos/distribucion',
        queryParameters: {if (anio != null) 'anio': anio});
    return resp.data;
  }

  static Future<List> getTendenciaFinanciera({int meses = 6}) async {
    final resp = await _dio.get('/reportes/finanzas/tendencia-mensual',
        queryParameters: {'meses': meses});
    return resp.data;
  }

  static Future<List> getPromedioAsistencia() async {
    final resp = await _dio.get('/reportes/asistencia/promedio-grupos');
    return resp.data;
  }

  static Future<List> getAvanceCatequesis() async {
    final resp = await _dio.get('/reportes/catequesis/avance');
    return resp.data;
  }

  // ─── SYNC ─────────────────────────────────────────────────────────────────

  static Future<Map<String, dynamic>> getSyncStatus() async {
    final resp = await _dio.get('/sync/status');
    return resp.data;
  }

  static Future<void> ejecutarSync() async {
    await _dio.post('/sync/ejecutar');
  }

  static Future<List> getSyncLogs() async {
    final resp = await _dio.get('/sync/logs');
    return resp.data;
  }
}
