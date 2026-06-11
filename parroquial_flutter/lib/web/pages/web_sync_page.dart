import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../core/network/api_service.dart';
import '../../core/offline/offline_provider.dart';
import '../../core/offline/offline_db.dart';
import '../../core/offline/offline_widgets.dart';
import '../../core/widgets/shared_widgets.dart';
import '../../core/theme/app_theme.dart';
import '../widgets/web_scaffold.dart';

class WebSyncPage extends StatefulWidget {
  const WebSyncPage({super.key});
  @override
  State<WebSyncPage> createState() => _WebSyncPageState();
}

class _WebSyncPageState extends State<WebSyncPage> {
  Map<String, dynamic>? _serverStatus;
  List _serverLogs = [];
  List _localQueue = [];
  List _localAsistencias = [];
  List _localMovimientos = [];
  bool _loading = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final offline = context.read<OfflineProvider>();
      final futures = <Future>[
        OfflineDb.getPendingQueue(),
        OfflineDb.getPendingAsistencias(),
        OfflineDb.getPendingMovimientos(),
      ];
      if (offline.isOnline) {
        futures.addAll([
          ApiService.getSyncStatus(),
          ApiService.getSyncLogs(),
        ]);
      }
      final results = await Future.wait(futures);
      setState(() {
        _localQueue = results[0] as List;
        _localAsistencias = results[1] as List;
        _localMovimientos = results[2] as List;
        if (offline.isOnline && results.length > 3) {
          _serverStatus = results[3] as Map<String, dynamic>;
          _serverLogs = results[4] as List;
        }
      });
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final offline = context.watch<OfflineProvider>();

    return WebScaffold(
      title: 'Sincronización',
      actions: [
        ElevatedButton.icon(
          onPressed: offline.isOnline && !offline.syncing
              ? () async {
                  await offline.syncNow();
                  await _load();
                  if (mounted) {
                    showSuccessSnack(
                        context, offline.lastSyncResult ?? 'Sync completado');
                  }
                }
              : null,
          icon: offline.syncing
              ? const SizedBox(
                  width: 16,
                  height: 16,
                  child: CircularProgressIndicator(
                      strokeWidth: 2, color: Colors.white))
              : const Icon(Icons.sync, size: 16),
          label: Text(offline.syncing
              ? 'Sincronizando...'
              : 'Sincronizar ahora'),
        ),
        const SizedBox(width: 8),
        IconButton(icon: const Icon(Icons.refresh), onPressed: _load),
        const SizedBox(width: 8),
      ],
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Estado de conexión
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Row(children: [
                        const Icon(Icons.wifi, color: AppTheme.primary),
                        const SizedBox(width: 12),
                        const Text('Estado de conexión',
                            style: TextStyle(
                                fontSize: 15, fontWeight: FontWeight.w700)),
                        const SizedBox(width: 16),
                        const ModoOfflineChip(),
                        const Spacer(),
                        if (offline.lastSyncTime != null)
                          Text(
                            'Último sync: ${offline.lastSyncTime!.hour.toString().padLeft(2, "0")}:${offline.lastSyncTime!.minute.toString().padLeft(2, "0")} · ${offline.lastSyncResult ?? ""}',
                            style: TextStyle(
                                fontSize: 12, color: Colors.grey.shade600),
                          ),
                      ]),
                    ),
                  ),
                  const SizedBox(height: 16),

                  // KPIs locales vs servidor
                  Row(children: [
                    Expanded(
                      child: Card(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(children: [
                                const Icon(Icons.phone_android,
                                    color: AppTheme.primary, size: 18),
                                const SizedBox(width: 8),
                                const Text('Cola local (dispositivo)',
                                    style: TextStyle(
                                        fontSize: 14,
                                        fontWeight: FontWeight.w700)),
                              ]),
                              const SizedBox(height: 12),
                              Row(children: [
                                _kpiBox('Cola general',
                                    _localQueue.length, AppTheme.primary),
                                const SizedBox(width: 8),
                                _kpiBox('Asistencias',
                                    _localAsistencias.length, Colors.teal),
                                const SizedBox(width: 8),
                                _kpiBox('Movimientos',
                                    _localMovimientos.length, AppTheme.accent),
                              ]),
                            ],
                          ),
                        ),
                      ),
                    ),
                    if (_serverStatus != null) ...[
                      const SizedBox(width: 12),
                      Expanded(
                        child: Card(
                          child: Padding(
                            padding: const EdgeInsets.all(16),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(children: [
                                  const Icon(Icons.cloud,
                                      color: Colors.indigo, size: 18),
                                  const SizedBox(width: 8),
                                  const Text('Estado del servidor',
                                      style: TextStyle(
                                          fontSize: 14,
                                          fontWeight: FontWeight.w700)),
                                ]),
                                const SizedBox(height: 12),
                                Row(children: [
                                  _kpiBox('Pendientes',
                                      _serverStatus!['pendientes'], Colors.orange),
                                  const SizedBox(width: 8),
                                  _kpiBox('Sincronizados',
                                      _serverStatus!['sincronizados'],
                                      AppTheme.success),
                                  const SizedBox(width: 8),
                                  _kpiBox('Errores',
                                      _serverStatus!['errores'], AppTheme.error),
                                ]),
                              ],
                            ),
                          ),
                        ),
                      ),
                    ],
                  ]),
                  const SizedBox(height: 16),

                  // Cola local detalle
                  if (_localQueue.isNotEmpty) ...[
                    const Text('Operaciones pendientes locales',
                        style: TextStyle(
                            fontSize: 15, fontWeight: FontWeight.w700)),
                    const SizedBox(height: 8),
                    Card(
                      child: WebDataTable(
                        columns: const [
                          'Tabla',
                          'Operación',
                          'Intentos',
                          'Error',
                          'Creado'
                        ],
                        rows: _localQueue
                            .map((item) => [
                                  item['tabla'],
                                  item['operacion'],
                                  item['intentos'],
                                  item['error'] ?? '—',
                                  item['created_at']
                                          ?.toString()
                                          .substring(0, 16) ??
                                      '—',
                                ])
                            .toList(),
                      ),
                    ),
                    const SizedBox(height: 16),
                  ],

                  // Logs del servidor
                  if (_serverLogs.isNotEmpty) ...[
                    const Text('Logs del servidor',
                        style: TextStyle(
                            fontSize: 15, fontWeight: FontWeight.w700)),
                    const SizedBox(height: 8),
                    Card(
                      child: WebDataTable(
                        columns: const [
                          'Tabla',
                          'Operación',
                          'ID',
                          'Sincronizado',
                          'Fecha'
                        ],
                        rows: _serverLogs
                            .map((log) => [
                                  log['tabla'],
                                  log['operacion'],
                                  log['registro_id'],
                                  EstadoChip(
                                      estado: (log['sincronizado'] as bool)
                                          ? 'activo'
                                          : 'pendiente'),
                                  log['creado_en']
                                          ?.toString()
                                          .substring(0, 16) ??
                                      '—',
                                ])
                            .toList(),
                      ),
                    ),
                  ],

                  if (_localQueue.isEmpty &&
                      _localAsistencias.isEmpty &&
                      _localMovimientos.isEmpty &&
                      _serverLogs.isEmpty)
                    const EmptyState(
                      icon: Icons.cloud_done,
                      title: 'Todo sincronizado',
                      subtitle:
                          'No hay operaciones pendientes en el dispositivo ni en el servidor',
                    ),
                ],
              ),
            ),
    );
  }

  Widget _kpiBox(String label, dynamic value, Color color) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.08),
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: color.withValues(alpha: 0.2)),
        ),
        child: Column(children: [
          Text('$value',
              style: TextStyle(
                  fontSize: 22, fontWeight: FontWeight.w800, color: color)),
          Text(label,
              style: const TextStyle(fontSize: 11, color: Colors.black54),
              textAlign: TextAlign.center),
        ]),
      ),
    );
  }
}
