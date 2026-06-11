import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../../core/network/api_service.dart';
import '../../../core/offline/offline_provider.dart';
import '../../../core/offline/offline_db.dart';
import '../../../core/offline/offline_widgets.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/widgets/charts.dart';
import '../../../core/theme/app_theme.dart';

class FinanzasPage extends StatefulWidget {
  const FinanzasPage({super.key});
  @override
  State<FinanzasPage> createState() => _FinanzasPageState();
}

class _FinanzasPageState extends State<FinanzasPage> with SingleTickerProviderStateMixin {
  late TabController _tabs;
  List _movimientos = [];
  Map? _resumen;
  bool _loading = false;
  int _page = 1, _pages = 1;
  String? _filtroTipo;

  @override
  void initState() {
    super.initState();
    _tabs = TabController(length: 2, vsync: this);
    _load();
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final results = await Future.wait([
        ApiService.getMovimientos(page: _page, size: 20, tipo: _filtroTipo),
        ApiService.getResumenMes(),
      ]);
      setState(() {
        _movimientos = results[0]['items'];
        _pages = results[0]['pages'];
        _resumen = results[1];
      });
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally {
      setState(() => _loading = false);
    }
  }

  void _showForm() {
    final conceptoCtrl = TextEditingController();
    final montoCtrl = TextEditingController();
    final fechaCtrl = TextEditingController(
        text: DateTime.now().toIso8601String().substring(0, 10));
    String tipo = 'ingreso';
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (ctx) {
        final offline = context.read<OfflineProvider>();
        return StatefulBuilder(
          builder: (ctx, setModalState) => Padding(
            padding: EdgeInsets.only(left: 16, right: 16, top: 16,
                bottom: MediaQuery.of(ctx).viewInsets.bottom + 16),
            child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
              const Text('Nuevo Movimiento', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
              const SizedBox(height: 16),
              DropdownButtonFormField<String>(
                value: tipo,
                decoration: const InputDecoration(labelText: 'Tipo'),
                items: const [
                  DropdownMenuItem(value: 'ingreso', child: Text('Ingreso')),
                  DropdownMenuItem(value: 'egreso', child: Text('Egreso')),
                ],
                onChanged: (v) => setModalState(() => tipo = v!),
              ),
              const SizedBox(height: 12),
              TextField(controller: conceptoCtrl, decoration: const InputDecoration(labelText: 'Concepto *')),
              const SizedBox(height: 12),
              Row(children: [
                Expanded(child: TextField(controller: montoCtrl,
                    decoration: const InputDecoration(labelText: 'Monto *', prefixText: '\$'),
                    keyboardType: const TextInputType.numberWithOptions(decimal: true))),
                const SizedBox(width: 12),
                Expanded(child: TextField(controller: fechaCtrl,
                    decoration: const InputDecoration(labelText: 'Fecha *'))),
              ]),
              const SizedBox(height: 20),
              SizedBox(width: double.infinity, child: ElevatedButton(
                onPressed: () async {
                  if (conceptoCtrl.text.isEmpty || montoCtrl.text.isEmpty) return;
                  final data = {
                    'tipo': tipo,
                    'concepto': conceptoCtrl.text,
                    'monto': double.parse(montoCtrl.text),
                    'fecha': fechaCtrl.text,
                  };
                  try {
                    if (offline.isOnline) {
                      await ApiService.createMovimiento(data);
                    } else {
                      await OfflineDb.saveMovimientoOffline(data);
                      await offline.enqueue('movimientos', 'CREATE', data);
                    }
                    if (mounted) {
                      Navigator.pop(context);
                      _load();
                      showSuccessSnack(context, offline.isOnline ? 'Movimiento guardado' : 'Guardado offline');
                    }
                  } catch (e) {
                    if (mounted) showErrorSnack(context, 'Error: $e');
                  }
                },
                child: const Text('Guardar'),
              )),
            ]),
          ),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Finanzas'),
          bottom: TabBar(controller: _tabs, tabs: const [
            Tab(text: 'Movimientos'),
            Tab(text: 'Resumen'),
          ]),
          actions: [IconButton(icon: const Icon(Icons.refresh), onPressed: _load)],
        ),
        floatingActionButton: FloatingActionButton(
          onPressed: _showForm,
          child: const Icon(Icons.add),
        ),
        body: _loading
            ? const Center(child: CircularProgressIndicator())
            : TabBarView(controller: _tabs, children: [
                // Movimientos
                Column(children: [
                  // Filtro tipo
                  Padding(
                    padding: const EdgeInsets.all(8),
                    child: Row(children: [
                      const Text('Filtrar: ', style: TextStyle(fontSize: 13)),
                      ChoiceChip(label: const Text('Todos'), selected: _filtroTipo == null,
                          onSelected: (_) { setState(() { _filtroTipo = null; _page = 1; }); _load(); }),
                      const SizedBox(width: 6),
                      ChoiceChip(label: const Text('Ingresos'), selected: _filtroTipo == 'ingreso',
                          onSelected: (_) { setState(() { _filtroTipo = 'ingreso'; _page = 1; }); _load(); }),
                      const SizedBox(width: 6),
                      ChoiceChip(label: const Text('Egresos'), selected: _filtroTipo == 'egreso',
                          onSelected: (_) { setState(() { _filtroTipo = 'egreso'; _page = 1; }); _load(); }),
                    ]),
                  ),
                  Expanded(
                    child: _movimientos.isEmpty
                        ? const EmptyState(icon: Icons.account_balance_wallet, title: 'Sin movimientos')
                        : ListView.builder(
                            itemCount: _movimientos.length,
                            itemBuilder: (_, i) {
                              final m = _movimientos[i];
                              final esIngreso = m['tipo'] == 'ingreso';
                              return ListTile(
                                leading: CircleAvatar(
                                  backgroundColor: esIngreso
                                      ? AppTheme.success.withValues(alpha: 0.1)
                                      : AppTheme.error.withValues(alpha: 0.1),
                                  child: Icon(
                                    esIngreso ? Icons.arrow_upward : Icons.arrow_downward,
                                    color: esIngreso ? AppTheme.success : AppTheme.error,
                                    size: 18,
                                  ),
                                ),
                                title: Text(m['concepto'],
                                    style: const TextStyle(fontWeight: FontWeight.w600)),
                                subtitle: Text(m['fecha']),
                                trailing: Text(
                                  '${esIngreso ? "+" : "-"}\$${(m['monto'] as num).toStringAsFixed(2)}',
                                  style: TextStyle(
                                    fontWeight: FontWeight.w700,
                                    color: esIngreso ? AppTheme.success : AppTheme.error,
                                    fontSize: 15,
                                  ),
                                ),
                              );
                            }),
                  ),
                  PaginationBar(currentPage: _page, totalPages: _pages,
                      onPageChanged: (p) { setState(() => _page = p); _load(); }),
                  const SizedBox(height: 8),
                ]),

                // Resumen
                _resumen == null
                    ? const Center(child: CircularProgressIndicator())
                    : ListView(
                        padding: const EdgeInsets.all(16),
                        children: [
                          Text('Resumen: ${_resumen!['periodo']}',
                              style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700)),
                          const SizedBox(height: 12),
                          Row(children: [
                            Expanded(child: StatCard(
                              title: 'Ingresos', icon: Icons.arrow_upward,
                              value: '\$${(_resumen!['total_ingresos'] as num).toStringAsFixed(0)}',
                              color: AppTheme.success)),
                            const SizedBox(width: 8),
                            Expanded(child: StatCard(
                              title: 'Egresos', icon: Icons.arrow_downward,
                              value: '\$${(_resumen!['total_egresos'] as num).toStringAsFixed(0)}',
                              color: AppTheme.error)),
                          ]),
                          const SizedBox(height: 8),
                          StatCard(
                            title: 'Saldo del mes', icon: Icons.balance,
                            value: '\$${(_resumen!['saldo'] as num).toStringAsFixed(2)}',
                            color: (_resumen!['saldo'] as num) >= 0 ? AppTheme.success : AppTheme.error),
                        ],
                      ),
              ]),
      ),
    );
  }
}
