import 'package:flutter/material.dart';
import '../../../core/network/api_service.dart';
import '../../../core/offline/offline_widgets.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/theme/app_theme.dart';

class ActasPage extends StatefulWidget {
  const ActasPage({super.key});
  @override
  State<ActasPage> createState() => _ActasPageState();
}

class _ActasPageState extends State<ActasPage> {
  List _items = [];
  int _total = 0, _page = 1, _pages = 1;
  bool _loading = false;
  bool? _filtroFirmada;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final data = await ApiService.getActas(page: _page, size: 20, firmada: _filtroFirmada);
      setState(() { _items = data['items']; _total = data['total']; _pages = data['pages']; });
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally { setState(() => _loading = false); }
  }

  Future<void> _firmar(Map acta) async {
    final ok = await showConfirmDialog(context,
        title: 'Firmar acta',
        content: '¿Firmar "${acta['titulo']}"? Esta acción no se puede deshacer.',
        confirmLabel: 'Firmar',
        confirmColor: AppTheme.primary);
    if (!ok) return;
    try {
      await ApiService.firmarActa(acta['id']);
      if (mounted) { showSuccessSnack(context, 'Acta firmada'); _load(); }
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(
          title: Text('Actas ($_total)'),
          actions: [IconButton(icon: const Icon(Icons.refresh), onPressed: _load)],
        ),
        floatingActionButton: FloatingActionButton(onPressed: _showForm, child: const Icon(Icons.add)),
        body: Column(children: [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            child: Row(children: [
              const Text('Filtrar: ', style: TextStyle(fontSize: 12)),
              ChoiceChip(label: const Text('Todas'), selected: _filtroFirmada == null,
                  onSelected: (_) { setState(() { _filtroFirmada = null; }); _load(); }),
              const SizedBox(width: 6),
              ChoiceChip(label: const Text('Firmadas'), selected: _filtroFirmada == true,
                  onSelected: (_) { setState(() { _filtroFirmada = _filtroFirmada == true ? null : true; }); _load(); }),
              const SizedBox(width: 6),
              ChoiceChip(label: const Text('Pendientes'), selected: _filtroFirmada == false,
                  onSelected: (_) { setState(() { _filtroFirmada = _filtroFirmada == false ? null : false; }); _load(); }),
            ]),
          ),
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : _items.isEmpty
                    ? EmptyState(icon: Icons.description, title: 'Sin actas', actionLabel: 'Nueva acta', onAction: _showForm)
                    : ListView.builder(
                        itemCount: _items.length,
                        itemBuilder: (_, i) {
                          final a = _items[i];
                          return Card(
                            margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                            child: ListTile(
                              leading: CircleAvatar(
                                backgroundColor: a['firmada']
                                    ? AppTheme.success.withValues(alpha: 0.1)
                                    : Colors.orange.withValues(alpha: 0.1),
                                child: Icon(
                                  a['firmada'] ? Icons.verified : Icons.pending,
                                  color: a['firmada'] ? AppTheme.success : Colors.orange,
                                  size: 18,
                                ),
                              ),
                              title: Text(a['titulo'],
                                  style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                              subtitle: Text('${a['numero']} · ${a['fecha']} · ${a['tipo']}'),
                              trailing: a['firmada']
                                  ? const Chip(label: Text('Firmada', style: TextStyle(fontSize: 11)))
                                  : TextButton(
                                      onPressed: () => _firmar(a),
                                      child: const Text('Firmar', style: TextStyle(fontSize: 11)),
                                    ),
                            ),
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

  void _showForm() {
    final numeroCtrl = TextEditingController();
    final tituloCtrl = TextEditingController();
    final contenidoCtrl = TextEditingController();
    final fechaCtrl = TextEditingController(text: DateTime.now().toIso8601String().substring(0, 10));
    String tipo = 'reunion';
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setModalState) => Padding(
          padding: EdgeInsets.only(left: 16, right: 16, top: 16,
              bottom: MediaQuery.of(ctx).viewInsets.bottom + 16),
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
            const Text('Nueva Acta', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
            const SizedBox(height: 16),
            Row(children: [
              Expanded(child: TextField(controller: numeroCtrl,
                  decoration: const InputDecoration(labelText: 'Número *'))),
              const SizedBox(width: 12),
              Expanded(child: TextField(controller: fechaCtrl,
                  decoration: const InputDecoration(labelText: 'Fecha *'))),
            ]),
            const SizedBox(height: 12),
            TextField(controller: tituloCtrl, decoration: const InputDecoration(labelText: 'Título *')),
            const SizedBox(height: 12),
            DropdownButtonFormField<String>(
              value: tipo,
              decoration: const InputDecoration(labelText: 'Tipo'),
              items: ['reunion','asamblea','compromiso','visita','otro']
                  .map((t) => DropdownMenuItem(value: t, child: Text(t))).toList(),
              onChanged: (v) => setModalState(() => tipo = v!),
            ),
            const SizedBox(height: 12),
            TextField(controller: contenidoCtrl,
                decoration: const InputDecoration(labelText: 'Contenido *'),
                maxLines: 4),
            const SizedBox(height: 20),
            SizedBox(width: double.infinity, child: ElevatedButton(
              onPressed: () async {
                if (numeroCtrl.text.isEmpty || tituloCtrl.text.isEmpty || contenidoCtrl.text.isEmpty) return;
                try {
                  await ApiService.createActa({
                    'numero': numeroCtrl.text,
                    'titulo': tituloCtrl.text,
                    'tipo': tipo,
                    'fecha': fechaCtrl.text,
                    'contenido': contenidoCtrl.text,
                  });
                  if (mounted) { Navigator.pop(context); _load(); }
                } catch (e) {
                  if (mounted) showErrorSnack(context, 'Error: $e');
                }
              },
              child: const Text('Guardar'),
            )),
          ]),
        ),
      ),
    );
  }
}
