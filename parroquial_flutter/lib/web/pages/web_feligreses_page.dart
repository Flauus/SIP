import 'package:flutter/material.dart';
import '../../core/network/api_service.dart';
import '../../core/widgets/shared_widgets.dart';
import '../../core/theme/app_theme.dart';
import '../../core/constants/app_constants.dart';
import '../widgets/web_scaffold.dart';

class WebFeligresesPage extends StatefulWidget {
  const WebFeligresesPage({super.key});
  @override
  State<WebFeligresesPage> createState() => _WebFeligresesPageState();
}

class _WebFeligresesPageState extends State<WebFeligresesPage> {
  List _items = [];
  int _total = 0, _page = 1, _pages = 1;
  bool _loading = false;
  String _buscar = '';
  final _searchCtrl = TextEditingController();

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final data = await ApiService.getFeligreses(
          page: _page,
          size: 25,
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

  void _showForm([Map? existing]) {
    showDialog(
      context: context,
      builder: (_) => Dialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        child: SizedBox(
          width: 480,
          child: _FeligresFormDialog(
            existing: existing,
            onSaved: () { Navigator.pop(context); _load(); },
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return WebScaffold(
      title: 'Feligreses ($_total)',
      actions: [
        SizedBox(
          width: 280,
          child: TextField(
            controller: _searchCtrl,
            decoration: InputDecoration(
              hintText: 'Buscar...',
              prefixIcon: const Icon(Icons.search, size: 18),
              isDense: true,
              suffixIcon: _buscar.isNotEmpty
                  ? IconButton(icon: const Icon(Icons.clear, size: 16),
                      onPressed: () { _searchCtrl.clear(); setState(() { _buscar = ''; _page = 1; }); _load(); })
                  : null,
            ),
            onChanged: (v) {
              setState(() { _buscar = v; _page = 1; });
              Future.delayed(const Duration(milliseconds: 400), _load);
            },
          ),
        ),
        const SizedBox(width: 8),
        ElevatedButton.icon(
          onPressed: () => _showForm(),
          icon: const Icon(Icons.person_add, size: 16),
          label: const Text('Nuevo feligrés'),
        ),
        const SizedBox(width: 8),
      ],
      body: Column(
        children: [
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : Padding(
                    padding: const EdgeInsets.all(16),
                    child: Card(
                      child: Column(
                        children: [
                          Expanded(
                            child: WebDataTable(
                              columns: const ['#', 'Nombre', 'Apellidos', 'Teléfono', 'Colonia', 'Estado', 'Acciones'],
                              emptyMessage: 'Sin feligreses registrados',
                              rows: _items.map((f) => [
                                f['id'],
                                f['nombre'],
                                f['apellidos'],
                                f['telefono'] ?? '—',
                                f['colonia'] ?? '—',
                                EstadoChip(estado: f['activo'] ? 'activo' : 'inactivo'),
                                Row(mainAxisSize: MainAxisSize.min, children: [
                                  IconButton(
                                    icon: const Icon(Icons.edit, size: 16),
                                    tooltip: 'Editar',
                                    onPressed: () => _showForm(f),
                                  ),
                                  IconButton(
                                    icon: const Icon(Icons.block, size: 16, color: Colors.red),
                                    tooltip: 'Desactivar',
                                    onPressed: () => _delete(f),
                                  ),
                                ]),
                              ]).toList(),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
          ),
          PaginationBar(
            currentPage: _page,
            totalPages: _pages,
            onPageChanged: (p) { setState(() => _page = p); _load(); },
          ),
          const SizedBox(height: 8),
        ],
      ),
    );
  }

  Future<void> _delete(Map f) async {
    final ok = await showConfirmDialog(context,
        title: 'Desactivar feligrés',
        content: '¿Desactivar a ${f['nombre']} ${f['apellidos']}?',
        confirmLabel: 'Desactivar',
        confirmColor: AppTheme.error);
    if (ok) {
      await ApiService.deleteFeligres(f['id']);
      _load();
    }
  }
}

class _FeligresFormDialog extends StatefulWidget {
  final Map? existing;
  final VoidCallback onSaved;
  const _FeligresFormDialog({this.existing, required this.onSaved});
  @override
  State<_FeligresFormDialog> createState() => _FeligresFormDialogState();
}

class _FeligresFormDialogState extends State<_FeligresFormDialog> {
  final _form = GlobalKey<FormState>();
  final _nombre = TextEditingController();
  final _apellidos = TextEditingController();
  final _telefono = TextEditingController();
  final _colonia = TextEditingController();
  final _email = TextEditingController();
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    if (widget.existing != null) {
      final f = widget.existing!;
      _nombre.text = f['nombre'] ?? '';
      _apellidos.text = f['apellidos'] ?? '';
      _telefono.text = f['telefono'] ?? '';
      _colonia.text = f['colonia'] ?? '';
      _email.text = f['email'] ?? '';
    }
  }

  Future<void> _save() async {
    if (!_form.currentState!.validate()) return;
    setState(() => _saving = true);
    try {
      final data = {
        'nombre': _nombre.text.trim(),
        'apellidos': _apellidos.text.trim(),
        if (_telefono.text.isNotEmpty) 'telefono': _telefono.text.trim(),
        if (_colonia.text.isNotEmpty) 'colonia': _colonia.text.trim(),
        if (_email.text.isNotEmpty) 'email': _email.text.trim(),
      };
      if (widget.existing != null) {
        await ApiService.updateFeligres(widget.existing!['id'], data);
      } else {
        await ApiService.createFeligres(data);
      }
      widget.onSaved();
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally {
      setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Form(
        key: _form,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(widget.existing != null ? 'Editar feligrés' : 'Nuevo feligrés',
                style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700)),
            const SizedBox(height: 20),
            Row(children: [
              Expanded(child: TextFormField(controller: _nombre,
                  decoration: const InputDecoration(labelText: 'Nombre *'),
                  validator: (v) => v!.isEmpty ? 'Requerido' : null)),
              const SizedBox(width: 12),
              Expanded(child: TextFormField(controller: _apellidos,
                  decoration: const InputDecoration(labelText: 'Apellidos *'),
                  validator: (v) => v!.isEmpty ? 'Requerido' : null)),
            ]),
            const SizedBox(height: 12),
            Row(children: [
              Expanded(child: TextFormField(controller: _telefono,
                  decoration: const InputDecoration(labelText: 'Teléfono'),
                  keyboardType: TextInputType.phone)),
              const SizedBox(width: 12),
              Expanded(child: TextFormField(controller: _email,
                  decoration: const InputDecoration(labelText: 'Email'),
                  keyboardType: TextInputType.emailAddress)),
            ]),
            const SizedBox(height: 12),
            TextFormField(controller: _colonia,
                decoration: const InputDecoration(labelText: 'Colonia')),
            const SizedBox(height: 24),
            Row(mainAxisAlignment: MainAxisAlignment.end, children: [
              TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancelar')),
              const SizedBox(width: 12),
              ElevatedButton(
                onPressed: _saving ? null : _save,
                child: _saving
                    ? const SizedBox(width: 18, height: 18,
                        child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                    : Text(widget.existing != null ? 'Actualizar' : 'Guardar'),
              ),
            ]),
          ],
        ),
      ),
    );
  }
}
