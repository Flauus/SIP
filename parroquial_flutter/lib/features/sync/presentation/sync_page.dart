import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../../core/offline/offline_provider.dart';
import '../../../core/offline/offline_db.dart';
import '../../../core/offline/offline_widgets.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/theme/app_theme.dart';

class SyncPage extends StatefulWidget {
  const SyncPage({super.key});
  @override
  State<SyncPage> createState() => _SyncPageState();
}

class _SyncPageState extends State<SyncPage> {
  List _pendingAsistencias = [];
  List _pendingMovimientos = [];
  List _queue = [];
  bool _loading = false;

  @override
  void initState() {
    super.initState();
    _loadLocal();
  }

  Future<void> _loadLocal() async {
    setState(() => _loading = true);
    try {
      final results = await Future.wait([
        OfflineDb.getPendingAsistencias(),
        OfflineDb.getPendingMovimientos(),
        OfflineDb.getPendingQueue(),
      ]);
      setState(() {
        _pendingAsistencias = results[0];
        _pendingMovimientos = results[1];
        _queue = results[2];
      });
    } finally {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final offline = context.watch<OfflineProvider>();
    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Sincronización'),
          actions: [
            IconButton(icon: const Icon(Icons.refresh), onPressed: _loadLocal),
          ],
        ),
        body: _loading
            ? const Center(child: CircularProgressIndicator())
            : ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  // Estado conexión
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Estado de conexión',
                              style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
                          const SizedBox(height: 12),
                          Row(children: [
                            const ModoOfflineChip(),
                            const Spacer(),
                            if (offline.lastSyncTime != null)
                              Text(
                                'Último sync: ${offline.lastSyncTime!.hour.toString().padLeft(2,"0")}:${offline.lastSyncTime!.minute.toString().padLeft(2,"0")}',
                                style: TextStyle(fontSize: 12, color: Colors.grey.shade600),
                              ),
                          ]),
                          if (offline.lastSyncResult != null) ...[
                            const SizedBox(height: 8),
                            Text(offline.lastSyncResult!,
                                style: TextStyle(fontSize: 12, color: Colors.grey.shade600)),
                          ],
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),

                  // Resumen pendientes
                  Row(children: [
                    Expanded(child: _statTile('Cola general', _queue.length, Icons.queue, AppTheme.primary)),
                    const SizedBox(width: 8),
                    Expanded(child: _statTile('Asistencias', _pendingAsistencias.length, Icons.check_circle, Colors.teal)),
                    const SizedBox(width: 8),
                    Expanded(child: _statTile('Movimientos', _pendingMovimientos.length, Icons.account_balance_wallet, AppTheme.accent)),
                  ]),
                  const SizedBox(height: 16),

                  // Botón sync
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton.icon(
                      onPressed: offline.isOnline && !offline.syncing
                          ? () async {
                              await offline.syncNow();
                              await _loadLocal();
                              if (mounted) showSuccessSnack(context, offline.lastSyncResult ?? 'Sync completado');
                            }
                          : null,
                      icon: offline.syncing
                          ? const SizedBox(width: 18, height: 18,
                              child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                          : const Icon(Icons.sync),
                      label: Text(offline.syncing
                          ? 'Sincronizando...'
                          : offline.isOnline
                              ? 'Sincronizar ahora'
                              : 'Sin conexión'),
                    ),
                  ),
                  const SizedBox(height: 20),

                  // Cola pendiente
                  if (_queue.isNotEmpty) ...[
                    const Text('Cola de operaciones pendientes',
                        style: TextStyle(fontSize: 14, fontWeight: FontWeight.w700)),
                    const SizedBox(height: 8),
                    ..._queue.map((item) => Card(
                      margin: const EdgeInsets.only(bottom: 6),
                      child: ListTile(
                        dense: true,
                        leading: CircleAvatar(
                          radius: 16,
                          backgroundColor: AppTheme.primary.withValues(alpha: 0.1),
                          child: Text('${item['intentos']}',
                              style: const TextStyle(fontSize: 11, color: AppTheme.primary)),
                        ),
                        title: Text('${item['tabla']} · ${item['operacion']}',
                            style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
                        subtitle: item['error'] != null
                            ? Text(item['error'], style: const TextStyle(fontSize: 11, color: Colors.red))
                            : null,
                        trailing: Text(item['created_at']?.toString().substring(0, 16) ?? '',
                            style: const TextStyle(fontSize: 10, color: Colors.grey)),
                      ),
                    )),
                  ],

                  if (_queue.isEmpty && _pendingAsistencias.isEmpty && _pendingMovimientos.isEmpty)
                    const EmptyState(
                      icon: Icons.cloud_done,
                      title: 'Todo sincronizado',
                      subtitle: 'No hay operaciones pendientes',
                    ),
                ],
              ),
      ),
    );
  }

  Widget _statTile(String label, int count, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(children: [
          Icon(icon, color: color, size: 22),
          const SizedBox(height: 6),
          Text('$count', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: color)),
          Text(label, style: const TextStyle(fontSize: 11), textAlign: TextAlign.center),
        ]),
      ),
    );
  }
}
