import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:sqflite_common_ffi_web/sqflite_ffi_web.dart';
import 'package:sqflite/sqflite.dart';
import 'core/providers/auth_provider.dart';
import 'core/providers/stats_provider.dart';
import 'core/offline/offline_provider.dart';
import 'core/router/app_router.dart';
import 'core/theme/app_theme.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Inicializar sqflite para web
  if (kIsWeb) {
    databaseFactory = databaseFactoryFfiWeb;
  }

  runApp(const ParroquialApp());
}

class ParroquialApp extends StatefulWidget {
  const ParroquialApp({super.key});
  @override
  State<ParroquialApp> createState() => _ParroquialAppState();
}

class _ParroquialAppState extends State<ParroquialApp> {
  final _authProvider = AuthProvider();
  final _statsProvider = StatsProvider();
  final _offlineProvider = OfflineProvider();

  @override
  void initState() {
    super.initState();
    _authProvider.checkAuth();
    _offlineProvider.init();
  }

  @override
  void dispose() {
    _offlineProvider.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider.value(value: _authProvider),
        ChangeNotifierProvider.value(value: _statsProvider),
        ChangeNotifierProvider.value(value: _offlineProvider),
      ],
      child: Builder(
        builder: (context) {
          final auth = context.watch<AuthProvider>();
          return MaterialApp.router(
            title: 'Sistema Parroquial v5.0',
            debugShowCheckedModeBanner: false,
            theme: AppTheme.light,
            darkTheme: AppTheme.dark,
            themeMode: ThemeMode.light,
            routerConfig: AppRouter.router(auth),
          );
        },
      ),
    );
  }
}
