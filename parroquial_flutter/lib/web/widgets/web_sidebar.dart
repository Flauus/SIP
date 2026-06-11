import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import '../../core/providers/auth_provider.dart';
import '../../core/theme/app_theme.dart';
import '../../core/offline/offline_widgets.dart';

class WebSidebar extends StatelessWidget {
  final String currentRoute;
  const WebSidebar({super.key, required this.currentRoute});

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final rol = auth.user?.rol ?? '';

    final items = [
      _NavItem(Icons.dashboard, 'Dashboard', '/'),
      _NavItem(Icons.people, 'Feligreses', '/feligreses'),
      _NavItem(Icons.church, 'Sacramentos', '/sacramentos'),
      _NavItem(Icons.groups, 'Grupos', '/grupos'),
      _NavItem(Icons.check_circle, 'Asistencia', '/asistencia'),
      _NavItem(Icons.account_balance_wallet, 'Finanzas', '/finanzas'),
      _NavItem(Icons.inventory_2, 'Inventario', '/inventario'),
      _NavItem(Icons.description, 'Actas', '/actas'),
      if (['admin', 'parroco'].contains(rol))
        _NavItem(Icons.bar_chart, 'Reportes', '/reportes'),
      _NavItem(Icons.sync, 'Sincronización', '/sync'),
    ];

    return Container(
      width: 220,
      color: Colors.white,
      child: Column(
        children: [
          // Logo
          Container(
            padding: const EdgeInsets.all(20),
            decoration: const BoxDecoration(color: AppTheme.primary),
            child: Row(children: [
              const Icon(Icons.church, color: Colors.white, size: 28),
              const SizedBox(width: 10),
              const Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text('Sistema', style: TextStyle(color: Colors.white, fontSize: 14, fontWeight: FontWeight.w700)),
                  Text('Parroquial v5.0', style: TextStyle(color: Colors.white70, fontSize: 11)),
                ]),
              ),
            ]),
          ),
          // User info
          Container(
            padding: const EdgeInsets.all(12),
            color: AppTheme.primary.withValues(alpha: 0.05),
            child: Row(children: [
              CircleAvatar(
                radius: 18,
                backgroundColor: AppTheme.primary.withValues(alpha: 0.15),
                child: Text(
                  auth.user?.nombre.substring(0, 1) ?? 'U',
                  style: const TextStyle(color: AppTheme.primary, fontWeight: FontWeight.w700),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(auth.user?.nombre ?? '', style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600), overflow: TextOverflow.ellipsis),
                Text(auth.user?.rol ?? '', style: TextStyle(fontSize: 10, color: Colors.grey.shade600)),
              ])),
              const ModoOfflineChip(),
            ]),
          ),
          const Divider(height: 1),
          // Nav items
          Expanded(
            child: ListView(
              padding: const EdgeInsets.symmetric(vertical: 8),
              children: items.map((item) {
                final selected = currentRoute == item.route ||
                    (item.route != '/' && currentRoute.startsWith(item.route));
                return _SidebarTile(item: item, selected: selected);
              }).toList(),
            ),
          ),
          const Divider(height: 1),
          // Perfil + logout
          ListTile(
            dense: true,
            leading: const Icon(Icons.person_outline, size: 20),
            title: const Text('Mi perfil', style: TextStyle(fontSize: 13)),
            onTap: () => context.push('/perfil'),
          ),
          ListTile(
            dense: true,
            leading: const Icon(Icons.logout, color: Colors.red, size: 20),
            title: const Text('Cerrar sesión',
                style: TextStyle(fontSize: 13, color: Colors.red)),
            onTap: () => context.read<AuthProvider>().logout(),
          ),
          const SizedBox(height: 8),
        ],
      ),
    );
  }
}

class _SidebarTile extends StatelessWidget {
  final _NavItem item;
  final bool selected;
  const _SidebarTile({required this.item, required this.selected});

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 8, vertical: 1),
      decoration: BoxDecoration(
        color: selected ? AppTheme.primary.withValues(alpha: 0.1) : null,
        borderRadius: BorderRadius.circular(8),
      ),
      child: ListTile(
        dense: true,
        leading: Icon(item.icon,
            size: 20,
            color: selected ? AppTheme.primary : Colors.grey.shade600),
        title: Text(item.label,
            style: TextStyle(
              fontSize: 13,
              fontWeight: selected ? FontWeight.w600 : FontWeight.normal,
              color: selected ? AppTheme.primary : Colors.black87,
            )),
        onTap: () => context.go(item.route),
      ),
    );
  }
}

class _NavItem {
  final IconData icon;
  final String label;
  final String route;
  _NavItem(this.icon, this.label, this.route);
}
