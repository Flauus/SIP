import 'dart:convert';
import '../network/api_service.dart';
import 'offline_db.dart';
import 'connectivity_service.dart';

class SyncQueue {
  static final SyncQueue _instance = SyncQueue._internal();
  factory SyncQueue() => _instance;
  SyncQueue._internal();

  bool _syncing = false;

  Future<void> enqueue(String tabla, String operacion, Map<String, dynamic> datos) async {
    await OfflineDb.enqueue(tabla, operacion, jsonEncode(datos));
  }

  Future<SyncResult> processQueue() async {
    if (_syncing) return SyncResult(processed: 0, failed: 0);
    if (!ConnectivityService().isOnline) return SyncResult(processed: 0, failed: 0);

    _syncing = true;
    int processed = 0;
    int failed = 0;

    try {
      final items = await OfflineDb.getPendingQueue();
      for (final item in items) {
        try {
          final datos = jsonDecode(item['datos'] as String) as Map<String, dynamic>;
          await _dispatch(item['tabla'] as String, item['operacion'] as String, datos);
          await OfflineDb.removeFromQueue(item['id'] as int);
          processed++;
        } catch (e) {
          await OfflineDb.incrementRetry(item['id'] as int, e.toString());
          failed++;
        }
      }

      // Sync asistencias offline
      final asistencias = await OfflineDb.getPendingAsistencias();
      for (final a in asistencias) {
        try {
          await ApiService.registrarAsistenciaBulk(a['sesion_id'] as int, [
            {
              'sesion_id': a['sesion_id'],
              'feligres_id': a['feligres_id'],
              'presente': a['presente'] == 1,
              'justificada': a['justificada'] == 1,
              'nota': a['nota'],
            }
          ]);
          await OfflineDb.markAsistenciaSynced(a['id'] as int);
          processed++;
        } catch (e) {
          failed++;
        }
      }

      // Sync movimientos offline
      final movimientos = await OfflineDb.getPendingMovimientos();
      for (final m in movimientos) {
        try {
          await ApiService.createMovimiento({
            'tipo': m['tipo'],
            'concepto': m['concepto'],
            'monto': m['monto'],
            'fecha': m['fecha'],
            'notas': m['notas'],
          });
          await OfflineDb.markMovimientoSynced(m['id'] as int);
          processed++;
        } catch (e) {
          failed++;
        }
      }
    } finally {
      _syncing = false;
    }

    return SyncResult(processed: processed, failed: failed);
  }

  Future<void> _dispatch(String tabla, String operacion, Map<String, dynamic> datos) async {
    switch ('$tabla:$operacion') {
      case 'feligreses:CREATE':
        await ApiService.createFeligres(datos);
        break;
      case 'feligreses:UPDATE':
        await ApiService.updateFeligres(datos['id'] as int, datos);
        break;
      case 'sacramentos:CREATE':
        await ApiService.createSacramento(datos);
        break;
      case 'grupos:CREATE':
        await ApiService.createGrupo(datos);
        break;
      case 'movimientos:CREATE':
        await ApiService.createMovimiento(datos);
        break;
      default:
        throw Exception('Operación desconocida: $tabla:$operacion');
    }
  }

  Future<int> pendingCount() => OfflineDb.countPendingQueue();
}

class SyncResult {
  final int processed;
  final int failed;
  SyncResult({required this.processed, required this.failed});
  bool get hasErrors => failed > 0;
  @override
  String toString() => 'SyncResult(processed: $processed, failed: $failed)';
}
