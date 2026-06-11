import 'package:flutter/material.dart';
import '../../../core/network/api_service.dart';
import '../../../core/offline/offline_widgets.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/theme/app_theme.dart';

class InventarioPage extends StatefulWidget {
  const InventarioPage({super.key});
  @override
  State<InventarioPage> createState() => _InventarioPageState();
}

class _InventarioPageState extends State<InventarioPage> {
  List _items = [];
  int _total = 0, _page = 1, _pages = 1;
  bool _loading = false;
  String _buscar = '';
  String? _filtroEstado;
  final _searchCtrl = TextEditingController();

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final data = await ApiService.getInventario(
          page: _page, size: 20,
          buscar: _buscar.isEmpty ? null : _buscar,
          estado: _filtroEstado);
      setState(() { _items = data['items']; _total = data['total']; _pages = data['pages']; });
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally { setState(() => _loading = false); }
  }

  @override
  Widget build(BuildContext context) {
    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(
          title: Text('Inventario ($_total)'),
          actions: [IconButton(icon: const Icon(Icons.refresh), onPressed: _load)],
        ),
        floatingActionButton: FloatingActionButton(onPressed: _showForm, child: const Icon(Icons.add)),
        body: Column(children: [
          Padding(
            padding: const EdgeInsets.all(12),
            child: Column(children: [
              TextField(
                controller: _searchCtrl,
                decoration: InputDecoration(
                  hintText: 'Buscar en inventario...',
                  prefixIcon: const Icon(Icons.search),
                  suffixIcon: _buscar.isNotEmpty
                      ? IconButton(icon: const Icon(Icons.clear),
                          onPressed: () { _searchCtrl.clear(); setState(() { _buscar = ''; }); _load(); })
                      : null,
                ),
                onChanged: (v) { setState(() { _buscar = v; _page = 1; });
                  Future.delayed(const Duration(milliseconds: 400), _load); },
              ),
              const SizedBox(height: 8),
              SingleChildScrollView(scrollDirection: Axis.horizontal, child: Row(children: [
                const Text('Estado: ', style: TextStyle(fontSize: 12)),
                ...['bueno','regular','malo','baja'].map((e) => Padding(
                  padding: const EdgeInsets.only(right: 6),
                  child: ChoiceChip(label: Text(e), selected: _filtroEstado == e,
                      onSelected: (_) { setState(() { _filtroEstado = _filtroEstado == e ? null : e; _page = 1; }); _load(); }),
                )),
              ])),
            ]),
          ),
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : _items.isEmpty
                    ? EmptyState(icon: Icons.inventory_2, title: 'Sin items', actionLabel: 'Agregar', onAction: _showForm)
                    : ListView.builder(
                        itemCount: _items.length,
                        itemBuilder: (_, i) {
                          final item = _items[i];
                          final estadoColor = switch (item['estado']) {
                            'bueno' => Colors.green,
                            'regular' => Colors.orange,
                            'malo' => Colors.red,
                            _ => Colors.grey,
                          };
                          return ListTile(
                            leading: CircleAvatar(
                              backgroundColor: estadoColor.withValues(alpha: 0.1),
                              child: Icon(Icons.inventory_2, color: estadoColor, size: 18),
                            ),
                            title: Text(item['nombre'], style: const TextStyle(fontWeight: FontWeight.w600)),
                            subtitle: Text('Cantidad: ${item['cantidad']} ${item['unidad'] ?? ''} · ${item['ubicacion'] ?? 'Sin ubicación'}'),
                            trailing: Column(mainAxisSize: MainAxisSize.min, children: [
                              EstadoChip(estado: item['estado']),
                              if (item['valor_estimado'] != null)
                                Text('\$${(item['valor_estimado'] as num).toStringAsFixed(0)}',
                                    style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w600)),
                            ]),
                            onTap: () => _showEdit(item),
                          );
                        }),
          ),
          PaginationBar(currentPage: _page, totalPages: _pages,
              onPageChanged: (p) { setState(() => _page = p); _load(); }),
          const SizedBox(height: 8),
        ]),
      ),
    );
  }

  void _showForm([Map? existing]) {
    final nombreCtrl = TextEditingController(text: existing?['nombre'] ?? '');
    final cantidadCtrl = TextEditingController(text: existing?['cantidad']?.toString() ?? '1');
    final valorCtrl = TextEditingController(text: existing?['valor_estimado']?.toString() ?? '');
    String estado = existing?['estado'] ?? 'bueno';
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setModalState) => Padding(
          padding: EdgeInsets.only(left: 16, right: 16, top: 16,
              bottom: MediaQuery.of(ctx).viewInsets.bottom + 16),
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(existing != null ? 'Editar item' : 'Nuevo item',
                style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
            const SizedBox(height: 16),
            TextField(controller: nombreCtrl, decoration: const InputDecoration(labelText: 'Nombre *')),
            const SizedBox(height: 12),
            Row(children: [
              Expanded(child: TextField(controller: cantidadCtrl,
                  decoration: const InputDecoration(labelText: 'Cantidad'),
                  keyboardType: TextInputType.number)),
              const SizedBox(width: 12),
              Expanded(child: TextField(controller: valorCtrl,
                  decoration: const InputDecoration(labelText: 'Valor estimado', prefixText: '\$'),
                  keyboardType: const TextInputType.numberWithOptions(decimal: true))),
            ]),
            const SizedBox(height: 12),
            DropdownButtonFormField<String>(
              value: estado,
              decoration: const InputDecoration(labelText: 'Estado'),
              items: ['bueno','regular','malo'].map((e) =>
                  DropdownMenuItem(value: e, child: Text(e))).toList(),
              onChanged: (v) => setModalState(() => estado = v!),
            ),
            const SizedBox(height: 20),
            SizedBox(width: double.infinity, child: ElevatedButton(
              onPressed: () async {
                if (nombreCtrl.text.isEmpty) return;
                final data = {
                  'nombre': nombreCtrl.text,
                  'cantidad': int.tryParse(cantidadCtrl.text) ?? 1,
                  'estado': estado,
                  if (valorCtrl.text.isNotEmpty) 'valor_estimado': double.tryParse(valorCtrl.text),
                };
                try {
                  if (existing != null) {
                    await ApiService.updateItem(existing['id'], data);
                  } else {
                    await ApiService.createItem(data);
                  }
                  if (mounted) { Navigator.pop(context); _load(); }
                } catch (e) {
                  if (mounted) showErrorSnack(context, 'Error: $e');
                }
              },
              child: Text(existing != null ? 'Actualizar' : 'Guardar'),
            )),
          ]),
        ),
      ),
    );
  }

  void _showEdit(Map item) => _showForm(item);
}
