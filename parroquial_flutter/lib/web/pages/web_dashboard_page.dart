import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import '../../core/providers/stats_provider.dart';
import '../../core/theme/app_theme.dart';
import '../../core/widgets/charts.dart';
import '../../core/constants/app_constants.dart';
import '../widgets/web_scaffold.dart';

class WebDashboardPage extends StatefulWidget {
  const WebDashboardPage({super.key});
  @override
  State<WebDashboardPage> createState() => _WebDashboardPageState();
}

class _WebDashboardPageState extends State<WebDashboardPage> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<StatsProvider>().loadAll();
    });
  }

  @override
  Widget build(BuildContext context) {
    final stats = context.watch<StatsProvider>();
    final d = stats.dashboard;

    return WebScaffold(
      title: 'Dashboard',
      actions: [
        IconButton(
          icon: const Icon(Icons.refresh),
          tooltip: 'Actualizar',
          onPressed: () => context.read<StatsProvider>().loadAll(),
        ),
      ],
      body: stats.loading
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // KPIs Grid
                  if (d != null) ...[
                    const Text('Resumen general',
                        style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
                    const SizedBox(height: 16),
                    GridView.count(
                      shrinkWrap: true,
                      physics: const NeverScrollableScrollPhysics(),
                      crossAxisCount: 4,
                      mainAxisSpacing: 12,
                      crossAxisSpacing: 12,
                      childAspectRatio: 1.6,
                      children: [
                        WebStatCard(
                          title: 'Feligreses Activos',
                          value: '${d['feligreses_activos']}',
                          icon: Icons.people,
                          color: AppTheme.primary,
                          subtitle: 'de ${d['total_feligreses']} totales',
                          onTap: () => context.go('/feligreses'),
                        ),
                        WebStatCard(
                          title: 'Sacramentos',
                          value: '${d['total_sacramentos']}',
                          icon: Icons.church,
                          color: AppTheme.secondary,
                          onTap: () => context.go('/sacramentos'),
                        ),
                        WebStatCard(
                          title: 'Grupos Activos',
                          value: '${d['total_grupos']}',
                          icon: Icons.groups,
                          color: Colors.teal,
                          subtitle: '${d['miembros_grupos']} miembros',
                          onTap: () => context.go('/grupos'),
                        ),
                        WebStatCard(
                          title: 'Catecúmenos',
                          value: '${d['catecumenos_activos']}',
                          icon: Icons.menu_book,
                          color: AppTheme.accent,
                        ),
                        WebStatCard(
                          title: 'Ingresos del mes',
                          value: '\$${(d['total_ingresos_mes'] as num).toStringAsFixed(0)}',
                          icon: Icons.arrow_upward,
                          color: AppTheme.success,
                          onTap: () => context.go('/finanzas'),
                        ),
                        WebStatCard(
                          title: 'Egresos del mes',
                          value: '\$${(d['total_egresos_mes'] as num).toStringAsFixed(0)}',
                          icon: Icons.arrow_downward,
                          color: AppTheme.error,
                          onTap: () => context.go('/finanzas'),
                        ),
                        WebStatCard(
                          title: 'Saldo del mes',
                          value: '\$${(d['saldo_mes'] as num).toStringAsFixed(0)}',
                          icon: Icons.account_balance_wallet,
                          color: (d['saldo_mes'] as num) >= 0 ? AppTheme.success : AppTheme.error,
                        ),
                        WebStatCard(
                          title: 'Items Inventario',
                          value: '${d['items_inventario']}',
                          icon: Icons.inventory_2,
                          color: Colors.indigo,
                          onTap: () => context.go('/inventario'),
                        ),
                      ],
                    ),
                    const SizedBox(height: 28),

                    // Gráficas en 2 columnas
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        // Sacramentos donut
                        if (stats.sacramentosDistribucion.isNotEmpty)
                          Expanded(
                            child: Card(
                              child: Padding(
                                padding: const EdgeInsets.all(20),
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    const Text('Distribución de Sacramentos',
                                        style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
                                    const SizedBox(height: 16),
                                    ParroquialDonutChart(
                                      data: stats.sacramentosDistribucion.asMap().entries.map((e) {
                                        final colors = [AppTheme.primary, AppTheme.secondary,
                                            AppTheme.accent, Colors.teal, Colors.pink, Colors.indigo];
                                        return DonutData(
                                          AppConstants.sacramentoLabels[e.value['tipo']] ?? e.value['tipo'],
                                          (e.value['cantidad'] as num).toDouble(),
                                          colors[e.key % colors.length],
                                        );
                                      }).toList(),
                                      centerText: 'Sacramentos',
                                    ),
                                  ],
                                ),
                              ),
                            ),
                          ),
                        const SizedBox(width: 12),
                        // Tendencia financiera
                        if (stats.tendenciaFinanciera.isNotEmpty)
                          Expanded(
                            child: Card(
                              child: Padding(
                                padding: const EdgeInsets.all(20),
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    const Text('Tendencia Financiera (6 meses)',
                                        style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
                                    const SizedBox(height: 16),
                                    ParroquialLineChart(
                                      height: 220,
                                      series: [
                                        LineData('Ingresos',
                                            stats.tendenciaFinanciera.map((m) => (m['ingresos'] as num).toDouble()).toList(),
                                            AppTheme.success),
                                        LineData('Egresos',
                                            stats.tendenciaFinanciera.map((m) => (m['egresos'] as num).toDouble()).toList(),
                                            AppTheme.error),
                                      ],
                                    ),
                                    const SizedBox(height: 8),
                                    Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                                      _legend(AppTheme.success, 'Ingresos'),
                                      const SizedBox(width: 16),
                                      _legend(AppTheme.error, 'Egresos'),
                                    ]),
                                  ],
                                ),
                              ),
                            ),
                          ),
                      ],
                    ),
                    const SizedBox(height: 12),

                    // Asistencia grupos
                    if (stats.promedioAsistencia.isNotEmpty)
                      Card(
                        child: Padding(
                          padding: const EdgeInsets.all(20),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              const Text('Promedio de Asistencia por Grupo',
                                  style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
                              const SizedBox(height: 16),
                              ParroquialBarChart(
                                height: 160,
                                data: stats.promedioAsistencia.map((g) =>
                                    BarData(g['grupo'], (g['promedio_asistencia'] as num).toDouble())).toList(),
                              ),
                            ],
                          ),
                        ),
                      ),
                  ],
                ],
              ),
            ),
    );
  }

  Widget _legend(Color color, String label) => Row(mainAxisSize: MainAxisSize.min, children: [
    Container(width: 12, height: 12, decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(2))),
    const SizedBox(width: 4),
    Text(label, style: const TextStyle(fontSize: 12)),
  ]);
}
