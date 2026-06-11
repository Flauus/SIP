import 'package:flutter/material.dart';
import '../../../core/network/api_service.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/constants/app_constants.dart';

class FeligresesPage extends StatefulWidget {
  const FeligresesPage({super.key});
  @override
  State<FeligresesPage> createState() => _FeligresesPageState();
}

class _FeligresesPageState extends State<FeligresesPage> {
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
          page: _page, size: AppConstants.defaultPageSize, buscar: _buscar.isEmpty ? null : _buscar);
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
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (_) => _FeligresForm(
        existing: existing,
        onSaved: () {
          Navigator.pop(context);
          _load();
        },
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Feligreses ($_total)'),
        actions: [
          IconButton(icon: const Icon(Icons.refresh), onPressed: _load),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => _showForm(),
        child: const Icon(Icons.person_add),
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(12),
            child: TextField(
              controller: _searchCtrl,
              decoration: InputDecoration(
                hintText: 'Buscar feligrés...',
                prefixIcon: const Icon(Icons.search),
                suffixIcon: _buscar.isNotEmpty
                    ? IconButton(
                        icon: const Icon(Icons.clear),
                        onPressed: () {
                          _searchCtrl.clear();
                          setState(() => _buscar = '');
                          _load();
                        })
                    : null,
              ),
              onChanged: (v) {
                setState(() { _buscar = v; _page = 1; });
                Future.delayed(const Duration(milliseconds: 400), _load);
              },
            ),
          ),
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : _items.isEmpty
                    ? EmptyState(
                        icon: Icons.people_outline,
                        title: 'Sin feligreses',
                        subtitle: 'Toca + para registrar el primero',
                        actionLabel: 'Registrar',
                        onAction: () => _showForm(),
                      )
                    : ListView.builder(
                        itemCount: _items.length,
                        itemBuilder: (_, i) {
                          final f = _items[i];
                          return ListTile(
                            leading: CircleAvatar(
                              backgroundColor: AppTheme.primary.withValues(alpha: 0.1),
                              child: Text(
                                (f['nombre'] as String).substring(0, 1).toUpperCase(),
                                style: const TextStyle(
                                    color: AppTheme.primary, fontWeight: FontWeight.w700),
                              ),
                            ),
                            title: Text('${f['nombre']} ${f['apellidos']}',
                                style: const TextStyle(fontWeight: FontWeight.w600)),
                            subtitle: Text(f['colonia'] ?? f['telefono'] ?? ''),
                            trailing: EstadoChip(estado: f['activo'] ? 'activo' : 'inactivo'),
                            onTap: () => _showDetail(f),
                          );
                        },
                      ),
          ),
          PaginationBar(
            currentPage: _page,
            totalPages: _pages,
            onPageChanged: (p) {
              setState(() => _page = p);
              _load();
            },
          ),
          const SizedBox(height: 8),
        ],
      ),
    );
  }

  void _showDetail(Map f) {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (_) => _FeligresDetail(
        feligres: f,
        onEdit: () { Navigator.pop(context); _showForm(f); },
        onDelete: () async {
          Navigator.pop(context);
          final ok = await showConfirmDialog(context,
              title: 'Desactivar feligrés',
              content: '¿Desactivar a ${f['nombre']}?',
              confirmLabel: 'Desactivar',
              confirmColor: AppTheme.error);
          if (ok) {
            await ApiService.deleteFeligres(f['id']);
            _load();
          }
        },
      ),
    );
  }
}

// ─── Formulario ──────────────────────────────────────────────────────────────

class _FeligresForm extends StatefulWidget {
  final Map? existing;
  final VoidCallback onSaved;
  const _FeligresForm({this.existing, required this.onSaved});

  @override
  State<_FeligresForm> createState() => _FeligresFormState();
}

class _FeligresFormState extends State<_FeligresForm> {
  final _form = GlobalKey<FormState>();
  final _nombre = TextEditingController();
  final _apellidos = TextEditingController();
  final _telefono = TextEditingController();
  final _colonia = TextEditingController();
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    if (widget.existing != null) {
      _nombre.text = widget.existing!['nombre'] ?? '';
      _apellidos.text = widget.existing!['apellidos'] ?? '';
      _telefono.text = widget.existing!['telefono'] ?? '';
      _colonia.text = widget.existing!['colonia'] ?? '';
    }
  }

  Future<void> _save() async {
    if (!_form.currentState!.validate()) return;
    setState(() => _saving = true);
    try {
      final data = {
        'nombre': _nombre.text.trim(),
        'apellidos': _apellidos.text.trim(),
        'telefono': _telefono.text.trim(),
        'colonia': _colonia.text.trim(),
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
      padding: EdgeInsets.only(
          left: 16, right: 16, top: 16,
          bottom: MediaQuery.of(context).viewInsets.bottom + 16),
      child: Form(
        key: _form,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(widget.existing != null ? 'Editar feligrés' : 'Nuevo feligrés',
                style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
            const SizedBox(height: 16),
            TextFormField(
              controller: _nombre,
              decoration: const InputDecoration(labelText: 'Nombre *'),
              validator: (v) => v!.isEmpty ? 'Requerido' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _apellidos,
              decoration: const InputDecoration(labelText: 'Apellidos *'),
              validator: (v) => v!.isEmpty ? 'Requerido' : null,
            ),
            const SizedBox(height: 12),
            Row(children: [
              Expanded(child: TextFormField(
                controller: _telefono,
                decoration: const InputDecoration(labelText: 'Teléfono'),
                keyboardType: TextInputType.phone,
              )),
              const SizedBox(width: 12),
              Expanded(child: TextFormField(
                controller: _colonia,
                decoration: const InputDecoration(labelText: 'Colonia'),
              )),
            ]),
            const SizedBox(height: 20),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _saving ? null : _save,
                child: _saving
                    ? const SizedBox(height: 20, width: 20,
                        child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                    : Text(widget.existing != null ? 'Actualizar' : 'Guardar'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

// ─── Detalle ─────────────────────────────────────────────────────────────────

class _FeligresDetail extends StatelessWidget {
  final Map feligres;
  final VoidCallback onEdit;
  final VoidCallback onDelete;
  const _FeligresDetail({required this.feligres, required this.onEdit, required this.onDelete});

  @override
  Widget build(BuildContext context) {
    final f = feligres;
    return Padding(
      padding: const EdgeInsets.all(20),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(children: [
            CircleAvatar(
              radius: 28,
              backgroundColor: AppTheme.primary.withValues(alpha: 0.15),
              child: Text((f['nombre'] as String).substring(0, 1),
                  style: const TextStyle(fontSize: 24, color: AppTheme.primary, fontWeight: FontWeight.w700)),
            ),
            const SizedBox(width: 12),
            Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text('${f['nombre']} ${f['apellidos']}',
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
              EstadoChip(estado: f['activo'] ? 'activo' : 'inactivo'),
            ])),
          ]),
          const Divider(height: 24),
          if (f['telefono'] != null) _row(Icons.phone, f['telefono']),
          if (f['colonia'] != null) _row(Icons.location_on, f['colonia']),
          if (f['estado_civil'] != null) _row(Icons.favorite, f['estado_civil']),
          const SizedBox(height: 16),
          Row(children: [
            Expanded(child: OutlinedButton.icon(
                onPressed: onEdit, icon: const Icon(Icons.edit), label: const Text('Editar'))),
            const SizedBox(width: 12),
            Expanded(child: OutlinedButton.icon(
                onPressed: onDelete,
                icon: const Icon(Icons.block, color: Colors.red),
                label: const Text('Desactivar', style: TextStyle(color: Colors.red)),
                style: OutlinedButton.styleFrom(side: const BorderSide(color: Colors.red)))),
          ]),
        ],
      ),
    );
  }

  Widget _row(IconData icon, String text) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 4),
    child: Row(children: [
      Icon(icon, size: 16, color: Colors.grey),
      const SizedBox(width: 8),
      Text(text, style: const TextStyle(fontSize: 14)),
    ]),
  );
}
