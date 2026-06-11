import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../utils/platform_helper.dart';

// Mobile pages
import '../../features/auth/presentation/login_page.dart';
import '../../features/dashboard/presentation/dashboard_page.dart';
import '../../features/perfil/presentation/perfil_page.dart';
import '../../features/sacramentos/presentation/sacramentos_page.dart';
import '../../features/feligreses/presentation/feligreses_page.dart';
import '../../features/grupos/presentation/grupos_page.dart';
import '../../features/asistencia/presentation/asistencia_page.dart';
import '../../features/finanzas/presentation/finanzas_page.dart';
import '../../features/inventario/presentation/inventario_page.dart';
import '../../features/actas/presentation/actas_page.dart';
import '../../features/sync/presentation/sync_page.dart';

// Web pages
import '../../web/pages/web_dashboard_page.dart';
import '../../web/pages/web_feligreses_page.dart';
import '../../web/pages/web_finanzas_page.dart';
import '../../web/pages/web_actas_page.dart';
import '../../web/pages/web_inventario_page.dart';
import '../../web/pages/web_sync_page.dart';
import '../../web/pages/web_reportes_page.dart';

class AppRouter {
  static GoRouter router(AuthProvider auth) => GoRouter(
        refreshListenable: auth,
        redirect: (context, state) {
          final loggedIn = auth.status == AuthStatus.authenticated;
          final isLogin = state.matchedLocation == '/login';
          if (!loggedIn && !isLogin) return '/login';
          if (loggedIn && isLogin) return '/';
          return null;
        },
        routes: [
          GoRoute(path: '/login', builder: (_, __) => const LoginPage()),
          GoRoute(
            path: '/',
            builder: (ctx, _) => _adapt(ctx, const DashboardPage(), const WebDashboardPage()),
          ),
          GoRoute(
            path: '/feligreses',
            builder: (ctx, _) => _adapt(ctx, const FeligresesPage(), const WebFeligresesPage()),
          ),
          GoRoute(
            path: '/sacramentos',
            builder: (_, __) => const SacramentosPage(),
          ),
          GoRoute(
            path: '/grupos',
            builder: (_, __) => const GruposPage(),
          ),
          GoRoute(
            path: '/asistencia',
            builder: (_, __) => const AsistenciaPage(),
          ),
          GoRoute(
            path: '/finanzas',
            builder: (ctx, _) => _adapt(ctx, const FinanzasPage(), const WebFinanzasPage()),
          ),
          GoRoute(
            path: '/inventario',
            builder: (ctx, _) => _adapt(ctx, const InventarioPage(), const WebInventarioPage()),
          ),
          GoRoute(
            path: '/actas',
            builder: (ctx, _) => _adapt(ctx, const ActasPage(), const WebActasPage()),
          ),
          GoRoute(
            path: '/sync',
            builder: (ctx, _) => _adapt(ctx, const SyncPage(), const WebSyncPage()),
          ),
          GoRoute(
            path: '/reportes',
            builder: (_, __) => const WebReportesPage(),
          ),
          GoRoute(
            path: '/perfil',
            builder: (_, __) => const PerfilPage(),
          ),
        ],
        errorBuilder: (_, state) => Scaffold(
          body: Center(child: Text('Ruta no encontrada: ${state.error}')),
        ),
      );

  static Widget _adapt(BuildContext ctx, Widget mobile, Widget web) =>
      PlatformHelper.useWebLayout(ctx) ? web : mobile;
}
