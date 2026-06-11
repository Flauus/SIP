import 'package:flutter/foundation.dart';

class AppConstants {
  // ── URL del backend ──────────────────────────────────────────────────────
  // En web: si sirves Flutter desde el mismo origen que FastAPI, usa ''.
  // En móvil/desktop: usa la IP de tu servidor.
  // Ejemplos:
  //   Local Android emulator → 'http://10.0.2.2:8000/api/v1'
  //   Red local (dispositivo físico) → 'http://192.168.1.XX:8000/api/v1'
  //   Producción → 'https://tudominio.com/api/v1'
  static const String _backendHost = 'http://127.0.0.1:8000';

  static String get baseUrl => '$_backendHost/api/v1';
  static String get healthUrl => '$_backendHost/health';

  // ── Timeouts ─────────────────────────────────────────────────────────────
  static const int connectTimeout = 10000;
  static const int receiveTimeout = 30000;

  // ── Storage keys ─────────────────────────────────────────────────────────
  static const String accessTokenKey  = 'parroquial_access_token';
  static const String refreshTokenKey = 'parroquial_refresh_token';
  static const String userRolKey      = 'parroquial_user_rol';
  static const String userNameKey     = 'parroquial_user_name';

  // ── Sync ─────────────────────────────────────────────────────────────────
  static const int syncIntervalSeconds = 30;
  static const int maxSyncRetries = 5;

  // ── Paginación ───────────────────────────────────────────────────────────
  static const int defaultPageSize = 20;

  // ── Roles ────────────────────────────────────────────────────────────────
  static const List<String> rolesAdmin      = ['admin', 'parroco'];
  static const List<String> rolesSecretaria = ['admin', 'parroco', 'secretaria'];
  static const List<String> rolesCatequista = ['admin', 'parroco', 'secretaria', 'catequista'];

  // ── Labels ───────────────────────────────────────────────────────────────
  static const Map<String, String> sacramentoLabels = {
    'bautismo':          'Bautismo',
    'primera_comunion':  'Primera Comunión',
    'confirmacion':      'Confirmación',
    'matrimonio':        'Matrimonio',
    'orden_sacerdotal':  'Orden Sacerdotal',
    'uncion_enfermos':   'Unción de Enfermos',
  };
}
