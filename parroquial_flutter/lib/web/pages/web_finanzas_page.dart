import 'package:flutter/material.dart';
import '../../core/network/api_service.dart';
import '../../core/widgets/shared_widgets.dart';
import '../../core/widgets/charts.dart';
import '../../core/theme/app_theme.dart';
import '../widgets/web_scaffold.dart';

class WebFinanzasPage extends StatefulWidget {
  const WebFinanzasPage({super.key});
  @override
  State<WebFinanzasPage> createState() => _WebFinanzasPageState();
}

class _WebFinanzasPageState extends State<WebFinanzasPage>
    with SingleTickerProviderStateMixin {
  late TabController _tabs;
  List _movimientos = [];
  Map<String, dynamic>? _resumen;
  List _tendencia = [];
  bool _loading = false;
  int _page = 1, _pages = 1, _total = 0;
  String? _filtroTipo;

  @override
  void initState() {
    super.initState();
    _tabs = TabController(length: 3, vsync: this);
    _load();
  }

  @override
  void dispose() {
    _tabs.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final results = await Future.wait([
        ApiService.getMovimientos(page: _page, size: 25, tipo: _filtroTipo),
        ApiService.getResumenMes(),
        ApiService.getTendenciaFinanciera(meses: 6),
      ]);
      setState(() {
        final mov = results[0] as Map<String, dynamic>;
        _movimientos = mov['items'];
        _total = mov['total'];
        _pages = mov['pages'];
        _resumen = results[1] as Map<String, dynamic>;
        _tendencia = results[2] as List;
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
    showDialog(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDlg) => AlertDialog(
          title: const Text('Nuevo Movimiento'),
          content: SizedBox(
            width: 400,
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              DropdownButtonFormField<String>(
                value: tipo,
                decoration: const InputDecoration(labelText: 'Tipo'),
                items: const [
                  DropdownMenuItem(value: 'ingreso', child: Text('Ingreso')),
                  DropdownMenuItem(value: 'egreso', child: Text('Egreso')),
                ],
                onChanged: (v) => setDlg(() => tipo = v!),
              ),
              const SizedBox(height: 12),
              TextField(
                  controller: conceptoCtrl,
                  decoration: const InputDecoration(labelText: 'Concepto *')),
              const SizedBox(height: 12),
              Row(children: [
                Expanded(
                  child: TextField(
                      controller: montoCtrl,
                      decoration: const InputDecoration(
                          labelText: 'Monto', prefixText: '\$'),
                      keyboardType:
                          const TextInputType.numberWithOptions(decimal: true)),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: TextField(
                      controller: fechaCtrl,
                      decoration: const InputDecoration(labelText: 'Fecha')),
                ),
              ]),
            ]),
          ),
          actions: [
            TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: const Text('Cancelar')),
            ElevatedButton(
              onPressed: () async {
                if (conceptoCtrl.text.isEmpty || montoCtrl.text.isEmpty) return;
                try {
                  await ApiService.createMovimiento({
                    'tipo': tipo,
                    'concepto': conceptoCtrl.text,
                    'monto': double.parse(montoCtrl.text),
                    'fecha': fechaCtrl.text,
                  });
                  if (mounted) {
                    Navigator.pop(ctx);
                    _load();
                    showSuccessSnack(context, 'Movimiento registrado');
                  }
                } catch (e) {
                  if (mounted) showErrorSnack(context, 'Error: $e');
                }
              },
              child: const Text('Guardar'),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return WebScaffold(
      title: 'Finanzas${_resumen != null ? " · ${_resumen!['periodo']}" : ""}',
      actions: [
        ElevatedButton.icon(
          onPressed: _showForm,
          icon: const Icon(Icons.add, size: 16),
          label: const Text('Nuevo movimiento'),
        ),
        const SizedBox(width: 8),
        IconButton(icon: const Icon(Icons.refresh), onPressed: _load),
        const SizedBox(width: 8),
      ],
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : Column(children: [
              // Resumen cards
              if (_resumen != null)
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
                  child: Row(children: [
                    Expanded(
                      child: _summaryCard(
                        'Ingresos del mes',
                        '\$${(_resumen!['total_ingresos'] as num).toStringAsFixed(2)}',
                        Icons.arrow_upward,
                        AppTheme.success,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _summaryCard(
                        'Egresos del mes',
                        '\$${(_resumen!['total_egresos'] as num).toStringAsFixed(2)}',
                        Icons.arrow_downward,
                        AppTheme.error,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _summaryCard(
                        'Saldo del mes',
                        '\$${(_resumen!['saldo'] as num).toStringAsFixed(2)}',
                        Icons.account_balance_wallet,
                        (_resumen!['saldo'] as num) >= 0
                            ? AppTheme.success
                            : AppTheme.error,
                      ),
                    ),
                    if (_tendencia.isNotEmpty) ...[
                      const SizedBox(width: 12),
                      Expanded(
                        flex: 2,
                        child: Card(
                          child: Padding(
                            padding: const EdgeInsets.all(12),
                            child: ParroquialLineChart(
                              height: 70,
                              series: [
                                LineData(
                                    'Ingresos',
                                    _tendencia
                                        .map((m) =>
                                            (m['ingresos'] as num).toDouble())
                                        .toList(),
                                    AppTheme.success),
                                LineData(
                                    'Egresos',
                                    _tendencia
                                        .map((m) =>
                                            (m['egresos'] as num).toDouble())
                                        .toList(),
                                    AppTheme.error),
                              ],
                            ),
                          ),
                        ),
                      ),
                    ],
                  ]),
                ),
              // Filtros
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                child: Row(children: [
                  const Text('Filtrar: ',
                      style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
                  const SizedBox(width: 8),
                  ChoiceChip(
                      label: const Text('Todos'),
                      selected: _filtroTipo == null,
                      onSelected: (_) {
                        setState(() {
                          _filtroTipo = null;
                          _page = 1;
                        });
                        _load();
                      }),
                  const SizedBox(width: 6),
                  ChoiceChip(
                      label: const Text('Ingresos'),
                      selected: _filtroTipo == 'ingreso',
                      onSelected: (_) {
                        setState(() {
                          _filtroTipo =
                              _filtroTipo == 'ingreso' ? null : 'ingreso';
                          _page = 1;
                        });
                        _load();
                      }),
                  const SizedBox(width: 6),
                  ChoiceChip(
                      label: const Text('Egresos'),
                      selected: _filtroTipo == 'egreso',
                      onSelected: (_) {
                        setState(() {
                          _filtroTipo =
                              _filtroTipo == 'egreso' ? null : 'egreso';
                          _page = 1;
                        });
                        _load();
                      }),
                  const Spacer(),
                  Text('$_total movimientos',
                      style: TextStyle(
                          fontSize: 13, color: Colors.grey.shade600)),
                ]),
              ),
              // Tabla
              Expanded(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(16, 0, 16, 0),
                  child: Card(
                    child: _movimientos.isEmpty
                        ? const EmptyState(
                            icon: Icons.account_balance_wallet,
                            title: 'Sin movimientos',
                            subtitle: 'Registra el primer movimiento financiero')
                        : WebDataTable(
                            columns: const [
                              '#',
                              'Tipo',
                              'Concepto',
                              'Monto',
                              'Fecha',
                              'Notas'
                            ],
                            rows: _movimientos.map((m) {
                              final esIngreso = m['tipo'] == 'ingreso';
                              return [
                                m['id'],
                                Row(mainAxisSize: MainAxisSize.min, children: [
                                  Icon(
                                      esIngreso
                                          ? Icons.arrow_upward
                                          : Icons.arrow_downward,
                                      size: 14,
                                      color: esIngreso
                                          ? AppTheme.success
                                          : AppTheme.error),
                                  const SizedBox(width: 4),
                                  Text(m['tipo'],
                                      style: TextStyle(
                                          color: esIngreso
                                              ? AppTheme.success
                                              : AppTheme.error,
                                          fontWeight: FontWeight.w600,
                                          fontSize: 12)),
                                ]),
                                m['concepto'],
                                Text(
                                  '${esIngreso ? "+" : "-"}\$${(m['monto'] as num).toStringAsFixed(2)}',
                                  style: TextStyle(
                                      fontWeight: FontWeight.w700,
                                      color: esIngreso
                                          ? AppTheme.success
                                          : AppTheme.error),
                                ),
                                m['fecha'],
                                m['notas'] ?? '—',
                              ];
                            }).toList(),
                          ),
                  ),
                ),
              ),
              PaginationBar(
                  currentPage: _page,
                  totalPages: _pages,
                  onPageChanged: (p) {
                    setState(() => _page = p);
                    _load();
                  }),
              const SizedBox(height: 8),
            ]),
    );
  }

  Widget _summaryCard(String title, String value, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
                color: color.withValues(alpha: 0.1),
                borderRadius: BorderRadius.circular(8)),
            child: Icon(icon, color: color, size: 20),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(value,
                  style: TextStyle(
                      fontSize: 18, fontWeight: FontWeight.w800, color: color)),
              Text(title,
                  style: const TextStyle(fontSize: 11, color: Colors.black54)),
            ]),
          ),
        ]),
      ),
    );
  }
}
