import 'package:flutter/material.dart';
import '../../core/network/api_service.dart';
import '../../core/widgets/shared_widgets.dart';
import '../../core/theme/app_theme.dart';
import '../widgets/web_scaffold.dart';

class WebInventarioPage extends StatefulWidget {
  const WebInventarioPage({super.key});
  @override
  State<WebInventarioPage> createState() => _WebInventarioPageState();
}

class _WebInventarioPageState extends State<WebInventarioPage> {
  List _items = [];
  Map<String, dynamic>? _stats;
  int _total = 0, _page = 1, _pages = 1;
  bool _loading = false;
  String? _filtroEstado;
  String _buscar = '';
  final _searchCtrl = TextEditingController();

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _searchCtrl.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final results = await Future.wait([
        ApiService.getInventario(
            page: _page,
            size: 25,
            buscar: _buscar.isEmpty ? null : _buscar,
            estado: _filtroEstado),
        ApiService.getEstadisticasInventario(),
      ]);
      setState(() {
        final data = results[0] as Map<String, dynamic>;
        _items = data['items'];
        _total = data['total'];
        _pages = data['pages'];
        _stats = results[1] as Map<String, dynamic>;
      });
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally {
      setState(() => _loading = false);
    }
  }

  void _showForm([Map? existing]) {
    final nombreCtrl =
        TextEditingController(text: existing?['nombre'] ?? '');
    final cantidadCtrl = TextEditingController(
        text: existing?['cantidad']?.toString() ?? '1');
    final valorCtrl = TextEditingController(
        text: existing?['valor_estimado']?.toString() ?? '');
    final ubicacionCtrl =
        TextEditingController(text: existing?['ubicacion'] ?? '');
    String estado = existing?['estado'] ?? 'bueno';

    showDialog(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDlg) => AlertDialog(
          title: Text(existing != null ? 'Editar item' : 'Nuevo item'),
          content: SizedBox(
            width: 460,
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              TextField(
                  controller: nombreCtrl,
                  decoration: const InputDecoration(labelText: 'Nombre *')),
              const SizedBox(height: 12),
              Row(children: [
                Expanded(
                    child: TextField(
                        controller: cantidadCtrl,
                        decoration:
                            const InputDecoration(labelText: 'Cantidad'),
                        keyboardType: TextInputType.number)),
                const SizedBox(width: 12),
                Expanded(
                    child: TextField(
                        controller: valorCtrl,
                        decoration: const InputDecoration(
                            labelText: 'Valor estimado', prefixText: '\$'),
                        keyboardType: const TextInputType.numberWithOptions(
                            decimal: true))),
              ]),
              const SizedBox(height: 12),
              Row(children: [
                Expanded(
                  child: DropdownButtonFormField<String>(
                    value: estado,
                    decoration: const InputDecoration(labelText: 'Estado'),
                    items: ['bueno', 'regular', 'malo']
                        .map((e) =>
                            DropdownMenuItem(value: e, child: Text(e)))
                        .toList(),
                    onChanged: (v) => setDlg(() => estado = v!),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                    child: TextField(
                        controller: ubicacionCtrl,
                        decoration:
                            const InputDecoration(labelText: 'Ubicación'))),
              ]),
            ]),
          ),
          actions: [
            TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: const Text('Cancelar')),
            ElevatedButton(
              onPressed: () async {
                if (nombreCtrl.text.isEmpty) return;
                final data = {
                  'nombre': nombreCtrl.text,
                  'cantidad': int.tryParse(cantidadCtrl.text) ?? 1,
                  'estado': estado,
                  if (valorCtrl.text.isNotEmpty)
                    'valor_estimado': double.tryParse(valorCtrl.text),
                  if (ubicacionCtrl.text.isNotEmpty)
                    'ubicacion': ubicacionCtrl.text,
                };
                try {
                  if (existing != null) {
                    await ApiService.updateItem(existing['id'], data);
                  } else {
                    await ApiService.createItem(data);
                  }
                  if (mounted) {
                    Navigator.pop(ctx);
                    _load();
                    showSuccessSnack(context,
                        existing != null ? 'Item actualizado' : 'Item creado');
                  }
                } catch (e) {
                  if (mounted) showErrorSnack(context, 'Error: $e');
                }
              },
              child: Text(existing != null ? 'Actualizar' : 'Guardar'),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return WebScaffold(
      title: 'Inventario ($_total)',
      actions: [
        SizedBox(
          width: 240,
          child: TextField(
            controller: _searchCtrl,
            decoration: InputDecoration(
              hintText: 'Buscar item...',
              prefixIcon: const Icon(Icons.search, size: 18),
              isDense: true,
              suffixIcon: _buscar.isNotEmpty
                  ? IconButton(
                      icon: const Icon(Icons.clear, size: 16),
                      onPressed: () {
                        _searchCtrl.clear();
                        setState(() {
                          _buscar = '';
                          _page = 1;
                        });
                        _load();
                      })
                  : null,
            ),
            onChanged: (v) {
              setState(() {
                _buscar = v;
                _page = 1;
              });
              Future.delayed(const Duration(milliseconds: 400), _load);
            },
          ),
        ),
        const SizedBox(width: 8),
        ElevatedButton.icon(
          onPressed: () => _showForm(),
          icon: const Icon(Icons.add, size: 16),
          label: const Text('Nuevo item'),
        ),
        const SizedBox(width: 8),
        IconButton(icon: const Icon(Icons.refresh), onPressed: _load),
        const SizedBox(width: 8),
      ],
      body: Column(children: [
        // Stats cards
        if (_stats != null)
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 12, 16, 0),
            child: Row(children: [
              _statCard('Total items', '${_stats!['total_items']}',
                  Icons.inventory_2, Colors.indigo),
              const SizedBox(width: 12),
              _statCard(
                  'Valor estimado',
                  '\$${(_stats!['valor_total_estimado'] as num).toStringAsFixed(0)}',
                  Icons.attach_money,
                  AppTheme.success),
              const SizedBox(width: 12),
              ...(_stats!['por_estado'] as List? ?? []).map((e) => Padding(
                    padding: const EdgeInsets.only(right: 12),
                    child: _statCard(
                      e['estado'],
                      '${e['cantidad']}',
                      Icons.circle,
                      switch (e['estado']) {
                        'bueno' => Colors.green,
                        'regular' => Colors.orange,
                        'malo' => Colors.red,
                        _ => Colors.grey,
                      },
                    ),
                  )),
            ]),
          ),
        // Filtros estado
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          child: Row(children: [
            const Text('Estado: ',
                style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
            const SizedBox(width: 8),
            ChoiceChip(
                label: const Text('Todos'),
                selected: _filtroEstado == null,
                onSelected: (_) {
                  setState(() {
                    _filtroEstado = null;
                    _page = 1;
                  });
                  _load();
                }),
            ...['bueno', 'regular', 'malo', 'baja'].map((e) => Padding(
                  padding: const EdgeInsets.only(left: 6),
                  child: ChoiceChip(
                      label: Text(e),
                      selected: _filtroEstado == e,
                      onSelected: (_) {
                        setState(() {
                          _filtroEstado = _filtroEstado == e ? null : e;
                          _page = 1;
                        });
                        _load();
                      }),
                )),
          ]),
        ),
        // Tabla
        Expanded(
          child: _loading
              ? const Center(child: CircularProgressIndicator())
              : Padding(
                  padding: const EdgeInsets.fromLTRB(16, 0, 16, 0),
                  child: Card(
                    child: _items.isEmpty
                        ? const EmptyState(
                            icon: Icons.inventory_2,
                            title: 'Sin items en inventario',
                            subtitle: 'Registra los bienes parroquiales')
                        : WebDataTable(
                            columns: const [
                              '#',
                              'Nombre',
                              'Cantidad',
                              'Estado',
                              'Ubicación',
                              'Valor',
                              'Acciones'
                            ],
                            rows: _items.map((item) => [
                                  item['id'],
                                  item['nombre'],
                                  '${item['cantidad']} ${item['unidad'] ?? ''}',
                                  EstadoChip(estado: item['estado']),
                                  item['ubicacion'] ?? '—',
                                  item['valor_estimado'] != null
                                      ? '\$${(item['valor_estimado'] as num).toStringAsFixed(0)}'
                                      : '—',
                                  Row(
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      IconButton(
                                          icon: const Icon(Icons.edit,
                                              size: 16),
                                          tooltip: 'Editar',
                                          onPressed: () => _showForm(item)),
                                    ],
                                  ),
                                ]).toList(),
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

  Widget _statCard(String title, String value, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        child: Row(mainAxisSize: MainAxisSize.min, children: [
          Icon(icon, color: color, size: 18),
          const SizedBox(width: 8),
          Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(value,
                style: TextStyle(
                    fontSize: 18, fontWeight: FontWeight.w800, color: color)),
            Text(title,
                style:
                    const TextStyle(fontSize: 11, color: Colors.black54)),
          ]),
        ]),
      ),
    );
  }
}
