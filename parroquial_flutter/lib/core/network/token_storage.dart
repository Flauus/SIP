import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../constants/app_constants.dart';

/// Almacenamiento seguro de tokens.
/// - Móvil/Desktop: FlutterSecureStorage (cifrado)
/// - Web: SharedPreferences (localStorage, sin cifrado adicional en browser)
class TokenStorage {
  static const _secure = FlutterSecureStorage(
    aOptions: AndroidOptions(encryptedSharedPreferences: true),
  );

  // ── escritura ─────────────────────────────────────────────────────────────

  static Future<void> saveTokens({
    required String accessToken,
    required String refreshToken,
  }) async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      await Future.wait([
        prefs.setString(AppConstants.accessTokenKey, accessToken),
        prefs.setString(AppConstants.refreshTokenKey, refreshToken),
      ]);
    } else {
      await Future.wait([
        _secure.write(key: AppConstants.accessTokenKey, value: accessToken),
        _secure.write(key: AppConstants.refreshTokenKey, value: refreshToken),
      ]);
    }
  }

  static Future<void> saveUserInfo({
    required String rol,
    required String nombre,
  }) async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      await Future.wait([
        prefs.setString(AppConstants.userRolKey, rol),
        prefs.setString(AppConstants.userNameKey, nombre),
      ]);
    } else {
      await Future.wait([
        _secure.write(key: AppConstants.userRolKey, value: rol),
        _secure.write(key: AppConstants.userNameKey, value: nombre),
      ]);
    }
  }

  // ── lectura ───────────────────────────────────────────────────────────────

  static Future<String?> getAccessToken() async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      return prefs.getString(AppConstants.accessTokenKey);
    }
    return _secure.read(key: AppConstants.accessTokenKey);
  }

  static Future<String?> getRefreshToken() async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      return prefs.getString(AppConstants.refreshTokenKey);
    }
    return _secure.read(key: AppConstants.refreshTokenKey);
  }

  static Future<String?> getUserRol() async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      return prefs.getString(AppConstants.userRolKey);
    }
    return _secure.read(key: AppConstants.userRolKey);
  }

  static Future<String?> getUserName() async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      return prefs.getString(AppConstants.userNameKey);
    }
    return _secure.read(key: AppConstants.userNameKey);
  }

  // ── limpieza ──────────────────────────────────────────────────────────────

  static Future<void> clearAll() async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      await Future.wait([
        prefs.remove(AppConstants.accessTokenKey),
        prefs.remove(AppConstants.refreshTokenKey),
        prefs.remove(AppConstants.userRolKey),
        prefs.remove(AppConstants.userNameKey),
      ]);
    } else {
      await _secure.deleteAll();
    }
  }
}
