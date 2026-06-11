import 'dart:async';
import 'package:flutter/foundation.dart';
import 'connectivity_service.dart';
import 'sync_queue.dart';
import 'offline_db.dart';

class OfflineProvider extends ChangeNotifier {
  final ConnectivityService _connectivity = ConnectivityService();
  final SyncQueue _queue = SyncQueue();
  StreamSubscription<bool>? _sub;

  bool _isOnline = true;
  int _pendingCount = 0;
  bool _syncing = false;
  String? _lastSyncResult;
  DateTime? _lastSyncTime;

  bool get isOnline => _isOnline;
  int get pendingCount => _pendingCount;
  bool get syncing => _syncing;
  String? get lastSyncResult => _lastSyncResult;
  DateTime? get lastSyncTime => _lastSyncTime;

  void init() {
    _connectivity.startMonitoring();
    _sub = _connectivity.onConnectivityChanged.listen((online) {
      _isOnline = online;
      notifyListeners();
      if (online) _autoSync();
    });
    _refreshCount();
  }

  Future<void> _autoSync() async {
    if (_syncing) return;
    _syncing = true;
    notifyListeners();
    final result = await _queue.processQueue();
    _lastSyncResult = result.failed == 0
        ? '${result.processed} registros sincronizados'
        : '${result.processed} ok · ${result.failed} errores';
    _lastSyncTime = DateTime.now();
    await _refreshCount();
    _syncing = false;
    notifyListeners();
  }

  Future<void> syncNow() => _autoSync();

  Future<void> _refreshCount() async {
    _pendingCount = await _queue.pendingCount();
    notifyListeners();
  }

  Future<void> enqueue(String tabla, String op, Map<String, dynamic> datos) async {
    await _queue.enqueue(tabla, op, datos);
    await _refreshCount();
    if (_isOnline) _autoSync();
  }

  @override
  void dispose() {
    _sub?.cancel();
    _connectivity.stopMonitoring();
    super.dispose();
  }
}
