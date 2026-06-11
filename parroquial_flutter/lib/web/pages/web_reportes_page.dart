import 'package:flutter/material.dart';
import '../../core/network/api_service.dart';
import '../../core/widgets/shared_widgets.dart';
import '../../core/widgets/charts.dart';
import '../../core/theme/app_theme.dart';
import '../../core/constants/app_constants.dart';
import '../widgets/web_scaffold.dart';

class WebReportesPage extends StatefulWidget {
  const WebReportesPage({super.key});
  @override
  State<WebReportesPage> createState() => _WebReportesPageState();
}

class _WebReportesPageState extends State<WebReportesPage>
    with SingleTickerProviderStateMixin {
  late TabController _tabs;
  bool _loading = false;

  // Data
  List _sacramentos = [];
  List _tendencia = [];
  List _asistencia = [];
  List _catequesis = [];
  List _inventario = [];
  List _crecimiento = [];

  @override
  void initState() {
    super.initState();
    _tabs = TabController(length: 6, vsync: this);
    _loadAll();
  }

  Future<void> _loadAll() async {
    setState(() => _loading = true);
    try {
      final results = await Future.wait([
        ApiService.getDistribucionSacramentos(),
        ApiService.getTendenciaFinanciera(meses: 12),
        ApiService.getPromedioAsistencia(),
        ApiService.getAvanceCatequesis(),
        ApiService.getEstadisticasInventario().then((m) => [m]),
        ApiService.getDistribucionSacramentos(), // reuse for crecimiento stub
      ]);
      setState(() {
        _sacramentos = results[0] as List;
        _tendencia = results[1] as List;
        _asistencia = results[2] as List;
        _catequesis = results[3] as List;
        _inventario = results[4] as List;
        _crecimiento = results[5] as List;
      });
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error cargando reportes: $e');
    } finally {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return WebScaffold(
      title: 'Reportes y Estadísticas',
      actions: [
        IconButton(icon: const Icon(Icons.refresh), onPressed: _loadAll, tooltip: 'Actualizar'),
        const SizedBox(width: 8),
      ],
      body: Column(
        children: [
          TabBar(
            controller: _tabs,
            isScrollable: true,
            tabAlignment: TabAlignment.start,
            tabs: const [
              Tab(text: 'Sacramentos'),
              Tab(text: 'Finanzas'),
              Tab(text: 'Asistencia'),
              Tab(text: 'Catequesis'),
              Tab(text: 'Inventario'),
              Tab(text: 'Crecimiento'),
            ],
          ),
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : TabBarView(
                    controller: _tabs,
                    children: [
                      _SacramentosTab(data: _sacramentos),
                      _FinanzasTab(data: _tendencia),
                      _AsistenciaTab(data: _asistencia),
                      _CatequesisTab(data: _catequesis),
                      _InventarioTab(data: _inventario),
                      _CrecimientoTab(data: _crecimiento),
                    ],
                  ),
          ),
        ],
      ),
    );
  }
}

// ─── SACRAMENTOS ─────────────────────────────────────────────────────────────

class _SacramentosTab extends StatelessWidget {
  final List data;
  const _SacramentosTab({required this.data});

  @override
  Widget build(BuildContext context) {
    if (data.isEmpty) return const EmptyState(icon: Icons.church, title: 'Sin datos');
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Expanded(
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                const Text('Distribución por tipo', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
                const SizedBox(height: 16),
                ParroquialBarChart(
                  height: 220,
                  data: data.map((s) => BarData(
                    AppConstants.sacramentoLabels[s['tipo']] ?? s['tipo'],
                    (s['cantidad'] as num).toDouble(),
                  )).toList(),
                ),
              ]),
            ),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                const Text('Porcentajes', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
                const SizedBox(height: 16),
                ...data.map((s) {
                  final pct = (s['porcentaje'] as num).toDouble();
                  return Padding(
                    padding: const EdgeInsets.symmetric(vertical: 6),
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                        Text(AppConstants.sacramentoLabels[s['tipo']] ?? s['tipo'],
                            style: const TextStyle(fontSize: 13)),
                        Text('${s['cantidad']} (${pct.toStringAsFixed(1)}%)',
                            style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
                      ]),
                      const SizedBox(height: 4),
                      LinearProgressIndicator(value: pct / 100, backgroundColor: Colors.grey.shade200,
                          valueColor: const AlwaysStoppedAnimation(AppTheme.secondary)),
                    ]),
                  );
                }),
              ]),
            ),
          ),
        ),
      ]),
    );
  }
}

// ─── FINANZAS ─────────────────────────────────────────────────────────────────

class _FinanzasTab extends StatelessWidget {
  final List data;
  const _FinanzasTab({required this.data});

  @override
  Widget build(BuildContext context) {
    if (data.isEmpty) return const EmptyState(icon: Icons.account_balance_wallet, title: 'Sin datos');
    double totalIngresos = data.fold(0, (s, m) => s + (m['ingresos'] as num));
    double totalEgresos = data.fold(0, (s, m) => s + (m['egresos'] as num));
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(child: Card(child: Padding(padding: const EdgeInsets.all(16), child: Column(children: [
            const Icon(Icons.arrow_upward, color: AppTheme.success, size: 28),
            Text('\$${totalIngresos.toStringAsFixed(2)}',
                style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800, color: AppTheme.success)),
            const Text('Total Ingresos (período)', style: TextStyle(fontSize: 12, color: Colors.grey)),
          ])))),
          const SizedBox(width: 12),
          Expanded(child: Card(child: Padding(padding: const EdgeInsets.all(16), child: Column(children: [
            const Icon(Icons.arrow_downward, color: AppTheme.error, size: 28),
            Text('\$${totalEgresos.toStringAsFixed(2)}',
                style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800, color: AppTheme.error)),
            const Text('Total Egresos (período)', style: TextStyle(fontSize: 12, color: Colors.grey)),
          ])))),
          const SizedBox(width: 12),
          Expanded(child: Card(child: Padding(padding: const EdgeInsets.all(16), child: Column(children: [
            Icon(Icons.balance, color: totalIngresos - totalEgresos >= 0 ? AppTheme.success : AppTheme.error, size: 28),
            Text('\$${(totalIngresos - totalEgresos).toStringAsFixed(2)}',
                style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800,
                    color: totalIngresos - totalEgresos >= 0 ? AppTheme.success : AppTheme.error)),
            const Text('Saldo neto', style: TextStyle(fontSize: 12, color: Colors.grey)),
          ])))),
        ]),
        const SizedBox(height: 16),
        Card(child: Padding(padding: const EdgeInsets.all(20), child: Column(
          crossAxisAlignment: CrossAxisAlignment.start, children: [
          const Text('Tendencia Mensual', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
          const SizedBox(height: 16),
          ParroquialLineChart(
            height: 240,
            series: [
              LineData('Ingresos', data.map((m) => (m['ingresos'] as num).toDouble()).toList(), AppTheme.success),
              LineData('Egresos', data.map((m) => (m['egresos'] as num).toDouble()).toList(), AppTheme.error),
              LineData('Saldo', data.map((m) => (m['saldo'] as num).toDouble()).toList(), AppTheme.primary),
            ],
          ),
        ]))),
      ]),
    );
  }
}

// ─── ASISTENCIA ───────────────────────────────────────────────────────────────

class _AsistenciaTab extends StatelessWidget {
  final List data;
  const _AsistenciaTab({required this.data});

  @override
  Widget build(BuildContext context) {
    if (data.isEmpty) return const EmptyState(icon: Icons.check_circle, title: 'Sin datos de asistencia');
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Card(child: Padding(padding: const EdgeInsets.all(20), child: Column(
        crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Text('Promedio de Asistencia por Grupo', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
        const SizedBox(height: 16),
        ParroquialBarChart(
          height: 220,
          data: data.map((g) => BarData(g['grupo'], (g['promedio_asistencia'] as num).toDouble())).toList(),
        ),
        const SizedBox(height: 20),
        ...data.map((g) => Padding(
          padding: const EdgeInsets.symmetric(vertical: 6),
          child: Row(children: [
            Expanded(child: Text(g['grupo'], style: const TextStyle(fontWeight: FontWeight.w600))),
            Text('${g['total_sesiones']} sesiones · ${g['total_miembros']} miembros',
                style: TextStyle(fontSize: 12, color: Colors.grey.shade600)),
            const SizedBox(width: 12),
            Text('Promedio: ${g['promedio_asistencia']}',
                style: const TextStyle(fontWeight: FontWeight.w700)),
          ]),
        )),
      ]))),
    );
  }
}

// ─── CATEQUESIS ───────────────────────────────────────────────────────────────

class _CatequesisTab extends StatelessWidget {
  final List data;
  const _CatequesisTab({required this.data});

  @override
  Widget build(BuildContext context) {
    if (data.isEmpty) return const EmptyState(icon: Icons.menu_book, title: 'Sin datos de catequesis');
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Card(child: Padding(padding: const EdgeInsets.all(20), child: Column(
        crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Text('Avance de Catequesis por Sacramento y Estado',
            style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
        const SizedBox(height: 16),
        WebDataTable(
          columns: const ['Sacramento', 'Estado', 'Cantidad'],
          rows: data.map((c) => [
            AppConstants.sacramentoLabels[c['tipo']] ?? c['tipo'],
            c['estado'],
            c['cantidad'],
          ]).toList(),
        ),
      ]))),
    );
  }
}

// ─── INVENTARIO ───────────────────────────────────────────────────────────────

class _InventarioTab extends StatelessWidget {
  final List data;
  const _InventarioTab({required this.data});

  @override
  Widget build(BuildContext context) {
    if (data.isEmpty) return const EmptyState(icon: Icons.inventory_2, title: 'Sin datos de inventario');
    final stats = data.isNotEmpty ? data[0] : {};
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(child: Card(child: Padding(padding: const EdgeInsets.all(16), child: Column(children: [
            const Icon(Icons.inventory_2, color: Colors.indigo, size: 28),
            Text('${stats['total_items'] ?? 0}',
                style: const TextStyle(fontSize: 28, fontWeight: FontWeight.w800, color: Colors.indigo)),
            const Text('Items totales', style: TextStyle(fontSize: 12, color: Colors.grey)),
          ])))),
          const SizedBox(width: 12),
          Expanded(child: Card(child: Padding(padding: const EdgeInsets.all(16), child: Column(children: [
            const Icon(Icons.attach_money, color: AppTheme.success, size: 28),
            Text('\$${((stats['valor_total_estimado'] ?? 0) as num).toStringAsFixed(2)}',
                style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: AppTheme.success)),
            const Text('Valor estimado', style: TextStyle(fontSize: 12, color: Colors.grey)),
          ])))),
        ]),
        const SizedBox(height: 16),
        if (stats['por_estado'] != null)
          Card(child: Padding(padding: const EdgeInsets.all(20), child: Column(
            crossAxisAlignment: CrossAxisAlignment.start, children: [
            const Text('Distribución por Estado', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
            const SizedBox(height: 16),
            ParroquialBarChart(
              data: (stats['por_estado'] as List).map((e) =>
                  BarData(e['estado'], (e['cantidad'] as num).toDouble())).toList(),
            ),
          ]))),
      ]),
    );
  }
}

// ─── CRECIMIENTO ─────────────────────────────────────────────────────────────

class _CrecimientoTab extends StatelessWidget {
  final List data;
  const _CrecimientoTab({required this.data});

  @override
  Widget build(BuildContext context) {
    return const SingleChildScrollView(
      padding: EdgeInsets.all(20),
      child: Card(child: Padding(padding: EdgeInsets.all(20), child: Column(
        crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text('Crecimiento de Feligresía', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
        SizedBox(height: 16),
        EmptyState(icon: Icons.trending_up, title: 'Datos de crecimiento anual',
            subtitle: 'Conecta /reportes/feligreses/crecimiento para ver la tendencia'),
      ]))),
    );
  }
}
