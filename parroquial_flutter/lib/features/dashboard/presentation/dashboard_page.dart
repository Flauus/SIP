import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import '../../../core/providers/auth_provider.dart';
import '../../../core/providers/stats_provider.dart';
import '../../../core/offline/offline_widgets.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/widgets/charts.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/constants/app_constants.dart';

class DashboardPage extends StatefulWidget {
  const DashboardPage({super.key});
  @override
  State<DashboardPage> createState() => _DashboardPageState();
}

class _DashboardPageState extends State<DashboardPage> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<StatsProvider>().loadAll();
    });
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final stats = context.watch<StatsProvider>();
    final d = stats.dashboard;

    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Dashboard'),
          actions: [
            IconButton(
              icon: const Icon(Icons.refresh),
              onPressed: () => context.read<StatsProvider>().loadAll(),
            ),
            IconButton(
              icon: const Icon(Icons.person_outline),
              onPressed: () => context.push('/perfil'),
            ),
          ],
        ),
        drawer: _buildDrawer(context, auth),
        body: stats.loading
            ? const Center(child: CircularProgressIndicator())
            : RefreshIndicator(
                onRefresh: () => context.read<StatsProvider>().loadAll(),
                child: ListView(
                  padding: const EdgeInsets.all(16),
                  children: [
                    // Saludo
                    Text('Bienvenido, ${auth.user?.nombre ?? ''}',
                        style: const TextStyle(
                            fontSize: 18, fontWeight: FontWeight.w700)),
                    const SizedBox(height: 4),
                    Text('Sistema Parroquial · ${auth.user?.rol ?? ''}',
                        style: TextStyle(color: Colors.grey.shade600, fontSize: 13)),
                    const SizedBox(height: 16),

                    // KPIs grid
                    if (d != null) ...[
                      GridView.count(
                        shrinkWrap: true,
                        physics: const NeverScrollableScrollPhysics(),
                        crossAxisCount: 2,
                        mainAxisSpacing: 10,
                        crossAxisSpacing: 10,
                        childAspectRatio: 1.4,
                        children: [
                          StatCard(
                            title: 'Feligreses',
                            value: '${d['feligreses_activos']}',
                            icon: Icons.people,
                            color: AppTheme.primary,
                            subtitle: 'de ${d['total_feligreses']} totales',
                            onTap: () => context.push('/feligreses'),
                          ),
                          StatCard(
                            title: 'Sacramentos',
                            value: '${d['total_sacramentos']}',
                            icon: Icons.church,
                            color: AppTheme.secondary,
                            onTap: () => context.push('/sacramentos'),
                          ),
                          StatCard(
                            title: 'Grupos',
                            value: '${d['total_grupos']}',
                            icon: Icons.groups,
                            color: Colors.teal,
                            subtitle: '${d['miembros_grupos']} miembros',
                            onTap: () => context.push('/grupos'),
                          ),
                          StatCard(
                            title: 'Saldo del mes',
                            value: '\$${(d['saldo_mes'] as num).toStringAsFixed(0)}',
                            icon: Icons.account_balance_wallet,
                            color: (d['saldo_mes'] as num) >= 0
                                ? AppTheme.success
                                : AppTheme.error,
                            onTap: () => context.push('/finanzas'),
                          ),
                          StatCard(
                            title: 'Catecúmenos',
                            value: '${d['catecumenos_activos']}',
                            icon: Icons.menu_book,
                            color: AppTheme.accent,
                          ),
                          StatCard(
                            title: 'Inventario',
                            value: '${d['items_inventario']}',
                            icon: Icons.inventory_2,
                            color: Colors.indigo,
                            onTap: () => context.push('/inventario'),
                          ),
                        ],
                      ),
                      const SizedBox(height: 20),

                      // Gráfica sacramentos
                      if (stats.sacramentosDistribucion.isNotEmpty) ...[
                        Card(
                          child: Padding(
                            padding: const EdgeInsets.all(16),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const Text('Sacramentos por tipo',
                                    style: TextStyle(
                                        fontSize: 15, fontWeight: FontWeight.w700)),
                                const SizedBox(height: 12),
                                ParroquialBarChart(
                                  data: stats.sacramentosDistribucion
                                      .map((s) => BarData(
                                            AppConstants.sacramentoLabels[s['tipo']] ??
                                                s['tipo'],
                                            (s['cantidad'] as num).toDouble(),
                                          ))
                                      .toList(),
                                ),
                              ],
                            ),
                          ),
                        ),
                        const SizedBox(height: 12),
                      ],

                      // Tendencia financiera
                      if (stats.tendenciaFinanciera.isNotEmpty) ...[
                        Card(
                          child: Padding(
                            padding: const EdgeInsets.all(16),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const Text('Tendencia financiera (6 meses)',
                                    style: TextStyle(
                                        fontSize: 15, fontWeight: FontWeight.w700)),
                                const SizedBox(height: 12),
                                ParroquialLineChart(
                                  series: [
                                    LineData(
                                      'Ingresos',
                                      stats.tendenciaFinanciera
                                          .map((m) =>
                                              (m['ingresos'] as num).toDouble())
                                          .toList(),
                                      AppTheme.success,
                                    ),
                                    LineData(
                                      'Egresos',
                                      stats.tendenciaFinanciera
                                          .map((m) =>
                                              (m['egresos'] as num).toDouble())
                                          .toList(),
                                      AppTheme.error,
                                    ),
                                  ],
                                ),
                              ],
                            ),
                          ),
                        ),
                      ],
                    ],
                  ],
                ),
              ),
        bottomNavigationBar: _buildBottomNav(context),
      ),
    );
  }

  Widget _buildBottomNav(BuildContext context) {
    return NavigationBar(
      destinations: const [
        NavigationDestination(icon: Icon(Icons.home_outlined), selectedIcon: Icon(Icons.home), label: 'Inicio'),
        NavigationDestination(icon: Icon(Icons.people_outlined), selectedIcon: Icon(Icons.people), label: 'Feligreses'),
        NavigationDestination(icon: Icon(Icons.church_outlined), selectedIcon: Icon(Icons.church), label: 'Sacramentos'),
        NavigationDestination(icon: Icon(Icons.account_balance_wallet_outlined), selectedIcon: Icon(Icons.account_balance_wallet), label: 'Finanzas'),
      ],
      selectedIndex: 0,
      onDestinationSelected: (i) {
        final routes = ['/', '/feligreses', '/sacramentos', '/finanzas'];
        context.go(routes[i]);
      },
    );
  }

  Drawer _buildDrawer(BuildContext context, AuthProvider auth) {
    return Drawer(
      child: ListView(
        padding: EdgeInsets.zero,
        children: [
          DrawerHeader(
            decoration: const BoxDecoration(color: AppTheme.primary),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(Icons.church, color: Colors.white, size: 40),
                const SizedBox(height: 8),
                Text(auth.user?.nombreCompleto ?? '',
                    style: const TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.w700)),
                Text(auth.user?.rol ?? '',
                    style: const TextStyle(color: Colors.white70, fontSize: 12)),
              ],
            ),
          ),
          _drawerItem(context, Icons.people, 'Feligreses', '/feligreses'),
          _drawerItem(context, Icons.church, 'Sacramentos', '/sacramentos'),
          _drawerItem(context, Icons.groups, 'Grupos', '/grupos'),
          _drawerItem(context, Icons.check_circle, 'Asistencia', '/asistencia'),
          _drawerItem(context, Icons.account_balance_wallet, 'Finanzas', '/finanzas'),
          _drawerItem(context, Icons.inventory_2, 'Inventario', '/inventario'),
          _drawerItem(context, Icons.description, 'Actas', '/actas'),
          _drawerItem(context, Icons.sync, 'Sincronización', '/sync'),
          const Divider(),
          _drawerItem(context, Icons.person, 'Mi perfil', '/perfil'),
          ListTile(
            leading: const Icon(Icons.logout, color: Colors.red),
            title: const Text('Cerrar sesión', style: TextStyle(color: Colors.red)),
            onTap: () => context.read<AuthProvider>().logout(),
          ),
        ],
      ),
    );
  }

  ListTile _drawerItem(BuildContext ctx, IconData icon, String label, String route) {
    return ListTile(
      leading: Icon(icon, color: AppTheme.primary),
      title: Text(label),
      onTap: () {
        Navigator.pop(ctx);
        ctx.push(route);
      },
    );
  }
}
