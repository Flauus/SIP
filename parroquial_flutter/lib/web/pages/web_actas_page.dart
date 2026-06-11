import 'package:flutter/material.dart';
import '../../core/network/api_service.dart';
import '../../core/widgets/shared_widgets.dart';
import '../../core/theme/app_theme.dart';
import '../widgets/web_scaffold.dart';

class WebActasPage extends StatefulWidget {
  const WebActasPage({super.key});
  @override
  State<WebActasPage> createState() => _WebActasPageState();
}

class _WebActasPageState extends State<WebActasPage> {
  List _items = [];
  int _total = 0, _page = 1, _pages = 1;
  bool _loading = false;
  bool? _filtroFirmada;
  final _searchCtrl = TextEditingController();
  String _buscar = '';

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
      final data = await ApiService.getActas(
          page: _page,
          size: 25,
          firmada: _filtroFirmada,
          buscar: _buscar.isEmpty ? null : _buscar);
      setState(() {
        _items = data['items'];
        _total = data['total'];
        _pages = data['pages'];
      });
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally {
      setState(() => _loading = false);
    }
  }

  Future<void> _firmar(Map acta) async {
    final ok = await showConfirmDialog(context,
        title: 'Firmar acta',
        content:
            '¿Firmar "${acta['titulo']}"?\nEsta acción no se puede deshacer.',
        confirmLabel: 'Firmar',
        confirmColor: AppTheme.primary);
    if (!ok) return;
    try {
      await ApiService.firmarActa(acta['id']);
      if (mounted) {
        showSuccessSnack(context, 'Acta firmada correctamente');
        _load();
      }
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    }
  }

  void _showForm([Map? existing]) {
    final numeroCtrl =
        TextEditingController(text: existing?['numero'] ?? '');
    final tituloCtrl =
        TextEditingController(text: existing?['titulo'] ?? '');
    final contenidoCtrl =
        TextEditingController(text: existing?['contenido'] ?? '');
    final fechaCtrl = TextEditingController(
        text: existing?['fecha'] ??
            DateTime.now().toIso8601String().substring(0, 10));
    String tipo = existing?['tipo'] ?? 'reunion';

    showDialog(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDlg) => AlertDialog(
          title: Text(existing != null ? 'Editar acta' : 'Nueva acta'),
          content: SizedBox(
            width: 520,
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              Row(children: [
                Expanded(
                    child: TextField(
                        controller: numeroCtrl,
                        decoration:
                            const InputDecoration(labelText: 'Número *'))),
                const SizedBox(width: 12),
                Expanded(
                    child: TextField(
                        controller: fechaCtrl,
                        decoration:
                            const InputDecoration(labelText: 'Fecha *'))),
              ]),
              const SizedBox(height: 12),
              TextField(
                  controller: tituloCtrl,
                  decoration: const InputDecoration(labelText: 'Título *')),
              const SizedBox(height: 12),
              DropdownButtonFormField<String>(
                value: tipo,
                decoration: const InputDecoration(labelText: 'Tipo'),
                items: ['reunion', 'asamblea', 'compromiso', 'visita', 'otro']
                    .map((t) => DropdownMenuItem(value: t, child: Text(t)))
                    .toList(),
                onChanged: (v) => setDlg(() => tipo = v!),
              ),
              const SizedBox(height: 12),
              TextField(
                  controller: contenidoCtrl,
                  decoration: const InputDecoration(labelText: 'Contenido *'),
                  maxLines: 5),
            ]),
          ),
          actions: [
            TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: const Text('Cancelar')),
            ElevatedButton(
              onPressed: () async {
                if (numeroCtrl.text.isEmpty ||
                    tituloCtrl.text.isEmpty ||
                    contenidoCtrl.text.isEmpty) return;
                try {
                  final data = {
                    'numero': numeroCtrl.text,
                    'titulo': tituloCtrl.text,
                    'tipo': tipo,
                    'fecha': fechaCtrl.text,
                    'contenido': contenidoCtrl.text,
                  };
                  if (existing != null) {
                    await ApiService.updateActa(existing['id'], data);
                  } else {
                    await ApiService.createActa(data);
                  }
                  if (mounted) {
                    Navigator.pop(ctx);
                    _load();
                    showSuccessSnack(context,
                        existing != null ? 'Acta actualizada' : 'Acta creada');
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
      title: 'Actas ($_total)',
      actions: [
        SizedBox(
          width: 240,
          child: TextField(
            controller: _searchCtrl,
            decoration: InputDecoration(
              hintText: 'Buscar acta...',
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
          label: const Text('Nueva acta'),
        ),
        const SizedBox(width: 8),
        IconButton(icon: const Icon(Icons.refresh), onPressed: _load),
        const SizedBox(width: 8),
      ],
      body: Column(children: [
        // Filtros
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          child: Row(children: [
            const Text('Filtrar: ',
                style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
            const SizedBox(width: 8),
            ChoiceChip(
                label: const Text('Todas'),
                selected: _filtroFirmada == null,
                onSelected: (_) {
                  setState(() {
                    _filtroFirmada = null;
                    _page = 1;
                  });
                  _load();
                }),
            const SizedBox(width: 6),
            ChoiceChip(
                label: const Text('Firmadas'),
                selected: _filtroFirmada == true,
                onSelected: (_) {
                  setState(() {
                    _filtroFirmada = _filtroFirmada == true ? null : true;
                    _page = 1;
                  });
                  _load();
                }),
            const SizedBox(width: 6),
            ChoiceChip(
                label: const Text('Pendientes'),
                selected: _filtroFirmada == false,
                onSelected: (_) {
                  setState(() {
                    _filtroFirmada = _filtroFirmada == false ? null : false;
                    _page = 1;
                  });
                  _load();
                }),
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
                            icon: Icons.description,
                            title: 'Sin actas registradas',
                            subtitle: 'Crea la primera acta parroquial')
                        : WebDataTable(
                            columns: const [
                              '#',
                              'Número',
                              'Título',
                              'Tipo',
                              'Fecha',
                              'Estado',
                              'Acciones'
                            ],
                            rows: _items.map((a) => [
                                  a['id'],
                                  a['numero'],
                                  a['titulo'],
                                  a['tipo'],
                                  a['fecha'],
                                  EstadoChip(
                                      estado: a['firmada']
                                          ? 'firmada'
                                          : 'pendiente'),
                                  Row(
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      if (!a['firmada'])
                                        IconButton(
                                            icon: const Icon(Icons.edit,
                                                size: 16),
                                            tooltip: 'Editar',
                                            onPressed: () => _showForm(a)),
                                      if (!a['firmada'])
                                        IconButton(
                                            icon: const Icon(Icons.verified,
                                                size: 16,
                                                color: AppTheme.primary),
                                            tooltip: 'Firmar',
                                            onPressed: () => _firmar(a)),
                                      if (a['firmada'])
                                        const Icon(Icons.lock,
                                            size: 16, color: Colors.grey),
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
}
