import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../core/theme/app_theme.dart';
import '../../core/offline/offline_widgets.dart';
import 'web_sidebar.dart';

/// Layout base para todas las páginas web
class WebScaffold extends StatelessWidget {
  final String title;
  final Widget body;
  final List<Widget>? actions;
  final Widget? fab;

  const WebScaffold({
    super.key,
    required this.title,
    required this.body,
    this.actions,
    this.fab,
  });

  @override
  Widget build(BuildContext context) {
    final route = GoRouterState.of(context).matchedLocation;
    return ConectividadBanner(
      child: Scaffold(
        body: Row(
          children: [
            WebSidebar(currentRoute: route),
            const VerticalDivider(width: 1),
            Expanded(
              child: Column(
                children: [
                  _TopBar(title: title, actions: actions),
                  Expanded(child: body),
                ],
              ),
            ),
          ],
        ),
        floatingActionButton: fab,
      ),
    );
  }
}

class _TopBar extends StatelessWidget {
  final String title;
  final List<Widget>? actions;
  const _TopBar({required this.title, this.actions});

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 60,
      padding: const EdgeInsets.symmetric(horizontal: 24),
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.05), blurRadius: 4, offset: const Offset(0, 2))],
      ),
      child: Row(
        children: [
          Text(title, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: AppTheme.primary)),
          const Spacer(),
          if (actions != null) ...actions!,
          const SizedBox(width: 8),
          const SyncBadge(child: Icon(Icons.sync, color: Colors.grey)),
        ],
      ),
    );
  }
}

/// Tabla de datos para web con columnas configurables
class WebDataTable extends StatelessWidget {
  final List<String> columns;
  final List<List<dynamic>> rows;
  final void Function(int index)? onRowTap;
  final String? emptyMessage;

  const WebDataTable({
    super.key,
    required this.columns,
    required this.rows,
    this.onRowTap,
    this.emptyMessage,
  });

  @override
  Widget build(BuildContext context) {
    if (rows.isEmpty) {
      return Center(
        child: Text(emptyMessage ?? 'Sin datos',
            style: TextStyle(color: Colors.grey.shade500, fontSize: 14)),
      );
    }
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: DataTable(
        headingRowColor: MaterialStateProperty.all(Colors.grey.shade50),
        dividerThickness: 0.5,
        columns: columns
            .map((c) => DataColumn(
                  label: Text(c,
                      style: const TextStyle(
                          fontWeight: FontWeight.w700, fontSize: 13)),
                ))
            .toList(),
        rows: rows.asMap().entries.map((entry) {
          return DataRow(
            onSelectChanged: onRowTap != null ? (_) => onRowTap!(entry.key) : null,
            cells: entry.value.map((cell) {
              return DataCell(
                cell is Widget
                    ? cell
                    : Text(cell?.toString() ?? '—',
                        style: const TextStyle(fontSize: 13)),
              );
            }).toList(),
          );
        }).toList(),
      ),
    );
  }
}

/// Tarjeta de KPI para el web dashboard (más grande que la móvil)
class WebStatCard extends StatelessWidget {
  final String title;
  final String value;
  final IconData icon;
  final Color? color;
  final String? subtitle;
  final String? trend;
  final VoidCallback? onTap;

  const WebStatCard({
    super.key,
    required this.title,
    required this.value,
    required this.icon,
    this.color,
    this.subtitle,
    this.trend,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final c = color ?? AppTheme.primary;
    return Card(
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: c.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Icon(icon, color: c, size: 24),
                  ),
                  if (trend != null)
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                      decoration: BoxDecoration(
                        color: trend!.startsWith('+')
                            ? Colors.green.withValues(alpha: 0.1)
                            : Colors.red.withValues(alpha: 0.1),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Text(trend!,
                          style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w600,
                              color: trend!.startsWith('+') ? Colors.green : Colors.red)),
                    ),
                ],
              ),
              const SizedBox(height: 16),
              Text(value,
                  style: TextStyle(
                      fontSize: 32,
                      fontWeight: FontWeight.w800,
                      color: c)),
              const SizedBox(height: 4),
              Text(title,
                  style: const TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                      color: Colors.black87)),
              if (subtitle != null) ...[
                const SizedBox(height: 2),
                Text(subtitle!,
                    style: TextStyle(fontSize: 12, color: Colors.grey.shade500)),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
