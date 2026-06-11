import 'package:flutter/foundation.dart';
import 'package:sqflite/sqflite.dart';
import 'package:sqflite_common_ffi_web/sqflite_ffi_web.dart';
import 'package:path/path.dart';

class OfflineDb {
  static Database? _db;

  static Future<Database> get db async {
    _db ??= await _open();
    return _db!;
  }

  static Future<Database> _open() async {
    if (kIsWeb) {
      databaseFactory = databaseFactoryFfiWeb;
      return openDatabase(
        'parroquial_offline.db',
        version: 1,
        onCreate: _onCreate,
      );
    }
    final dbPath = await getDatabasesPath();
    return openDatabase(
      join(dbPath, 'parroquial_offline.db'),
      version: 1,
      onCreate: _onCreate,
    );
  }

  static Future<void> _onCreate(Database db, int version) async {
    await db.execute('''
      CREATE TABLE feligreses (
        id INTEGER PRIMARY KEY,
        nombre TEXT NOT NULL,
        apellidos TEXT NOT NULL,
        telefono TEXT,
        colonia TEXT,
        activo INTEGER DEFAULT 1,
        creado_en TEXT,
        synced INTEGER DEFAULT 1
      )
    ''');

    await db.execute('''
      CREATE TABLE grupos (
        id INTEGER PRIMARY KEY,
        nombre TEXT NOT NULL,
        tipo TEXT,
        lider_nombre TEXT,
        dia_reunion TEXT,
        hora_reunion TEXT,
        activo INTEGER DEFAULT 1,
        synced INTEGER DEFAULT 1
      )
    ''');

    await db.execute('''
      CREATE TABLE sesiones (
        id INTEGER PRIMARY KEY,
        grupo_id INTEGER NOT NULL,
        fecha TEXT NOT NULL,
        tema TEXT,
        synced INTEGER DEFAULT 1
      )
    ''');

    await db.execute('''
      CREATE TABLE asistencias_offline (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sesion_id INTEGER NOT NULL,
        feligres_id INTEGER NOT NULL,
        presente INTEGER DEFAULT 1,
        justificada INTEGER DEFAULT 0,
        nota TEXT,
        synced INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
      )
    ''');

    await db.execute('''
      CREATE TABLE movimientos_offline (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT NOT NULL,
        concepto TEXT NOT NULL,
        monto REAL NOT NULL,
        fecha TEXT NOT NULL,
        notas TEXT,
        synced INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
      )
    ''');

    await db.execute('''
      CREATE TABLE sync_queue (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tabla TEXT NOT NULL,
        operacion TEXT NOT NULL,
        datos TEXT NOT NULL,
        intentos INTEGER DEFAULT 0,
        error TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
      )
    ''');
  }

  // ─── FELIGRESES ───────────────────────────────────────────────────────────

  static Future<void> cacheFeligreses(List<Map<String, dynamic>> feligreses) async {
    final database = await db;
    final batch = database.batch();
    for (final f in feligreses) {
      batch.insert('feligreses', {
        'id': f['id'],
        'nombre': f['nombre'],
        'apellidos': f['apellidos'],
        'telefono': f['telefono'],
        'colonia': f['colonia'],
        'activo': f['activo'] ? 1 : 0,
        'creado_en': f['creado_en'],
        'synced': 1,
      }, conflictAlgorithm: ConflictAlgorithm.replace);
    }
    await batch.commit(noResult: true);
  }

  static Future<List<Map<String, dynamic>>> getFeligresLocales({String? buscar}) async {
    final database = await db;
    if (buscar != null && buscar.isNotEmpty) {
      return database.query('feligreses',
          where: 'nombre LIKE ? OR apellidos LIKE ?',
          whereArgs: ['%$buscar%', '%$buscar%'],
          orderBy: 'apellidos ASC');
    }
    return database.query('feligreses', orderBy: 'apellidos ASC');
  }

  // ─── GRUPOS ───────────────────────────────────────────────────────────────

  static Future<void> cacheGrupos(List<Map<String, dynamic>> grupos) async {
    final database = await db;
    final batch = database.batch();
    for (final g in grupos) {
      batch.insert('grupos', {
        'id': g['id'],
        'nombre': g['nombre'],
        'tipo': g['tipo'],
        'lider_nombre': g['lider_nombre'],
        'dia_reunion': g['dia_reunion'],
        'hora_reunion': g['hora_reunion'],
        'activo': g['activo'] ? 1 : 0,
        'synced': 1,
      }, conflictAlgorithm: ConflictAlgorithm.replace);
    }
    await batch.commit(noResult: true);
  }

  static Future<List<Map<String, dynamic>>> getGruposLocales() async {
    final database = await db;
    return database.query('grupos', where: 'activo = 1', orderBy: 'nombre ASC');
  }

  // ─── SESIONES ─────────────────────────────────────────────────────────────

  static Future<void> cacheSesiones(int grupoId, List<Map<String, dynamic>> sesiones) async {
    final database = await db;
    final batch = database.batch();
    for (final s in sesiones) {
      batch.insert('sesiones', {
        'id': s['id'],
        'grupo_id': grupoId,
        'fecha': s['fecha'],
        'tema': s['tema'],
        'synced': 1,
      }, conflictAlgorithm: ConflictAlgorithm.replace);
    }
    await batch.commit(noResult: true);
  }

  // ─── ASISTENCIA OFFLINE ───────────────────────────────────────────────────

  static Future<int> saveAsistenciaOffline(Map<String, dynamic> data) async {
    final database = await db;
    return database.insert('asistencias_offline', {
      ...data,
      'synced': 0,
      'created_at': DateTime.now().toIso8601String(),
    });
  }

  static Future<List<Map<String, dynamic>>> getPendingAsistencias() async {
    final database = await db;
    return database.query('asistencias_offline', where: 'synced = 0');
  }

  static Future<void> markAsistenciaSynced(int id) async {
    final database = await db;
    await database.update('asistencias_offline', {'synced': 1},
        where: 'id = ?', whereArgs: [id]);
  }

  // ─── MOVIMIENTOS OFFLINE ──────────────────────────────────────────────────

  static Future<int> saveMovimientoOffline(Map<String, dynamic> data) async {
    final database = await db;
    return database.insert('movimientos_offline', {
      ...data,
      'synced': 0,
      'created_at': DateTime.now().toIso8601String(),
    });
  }

  static Future<List<Map<String, dynamic>>> getPendingMovimientos() async {
    final database = await db;
    return database.query('movimientos_offline', where: 'synced = 0');
  }

  static Future<void> markMovimientoSynced(int id) async {
    final database = await db;
    await database.update('movimientos_offline', {'synced': 1},
        where: 'id = ?', whereArgs: [id]);
  }

  // ─── SYNC QUEUE ───────────────────────────────────────────────────────────

  static Future<int> enqueue(String tabla, String operacion, String datosJson) async {
    final database = await db;
    return database.insert('sync_queue', {
      'tabla': tabla,
      'operacion': operacion,
      'datos': datosJson,
      'intentos': 0,
      'created_at': DateTime.now().toIso8601String(),
    });
  }

  static Future<List<Map<String, dynamic>>> getPendingQueue({int maxIntentos = 5}) async {
    final database = await db;
    return database.query('sync_queue',
        where: 'intentos < ?', whereArgs: [maxIntentos], orderBy: 'id ASC');
  }

  static Future<void> removeFromQueue(int id) async {
    final database = await db;
    await database.delete('sync_queue', where: 'id = ?', whereArgs: [id]);
  }

  static Future<void> incrementRetry(int id, String error) async {
    final database = await db;
    await database.rawUpdate(
        'UPDATE sync_queue SET intentos = intentos + 1, error = ? WHERE id = ?',
        [error, id]);
  }

  static Future<int> countPendingQueue() async {
    final database = await db;
    final result = await database.rawQuery(
        'SELECT COUNT(*) as c FROM sync_queue WHERE intentos < 5');
    return (result.first['c'] as int?) ?? 0;
  }

  static Future<void> clearSynced() async {
    final database = await db;
    await database.delete('asistencias_offline', where: 'synced = 1');
    await database.delete('movimientos_offline', where: 'synced = 1');
  }
}
