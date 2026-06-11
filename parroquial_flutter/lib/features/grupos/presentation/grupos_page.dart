import 'package:flutter/material.dart';
import '../../../core/network/api_service.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/offline/offline_widgets.dart';

class GruposPage extends StatefulWidget {
  const GruposPage({super.key});
  @override
  State<GruposPage> createState() => _GruposPageState();
}

class _GruposPageState extends State<GruposPage> with SingleTickerProviderStateMixin {
  late TabController _tabs;
  List _grupos = [];
  bool _loading = false;
  Map? _grupoSel;
  List _miembros = [];
  List _sesiones = [];

  @override
  void initState() {
    super.initState();
    _tabs = TabController(length: 3, vsync: this);
    _load();
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final data = await ApiService.getGrupos(size: 100, activo: true);
      setState(() => _grupos = data['items']);
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally {
      setState(() => _loading = false);
    }
  }

  Future<void> _selectGrupo(Map g) async {
    setState(() { _grupoSel = g; _miembros = []; _sesiones = []; });
    try {
      final results = await Future.wait([
        ApiService.getMiembrosGrupo(g['id']),
        ApiService.getSesionesGrupo(g['id']),
      ]);
      setState(() { _miembros = results[0]; _sesiones = results[1]; });
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Grupos'),
          bottom: TabBar(controller: _tabs, tabs: const [
            Tab(text: 'Grupos'),
            Tab(text: 'Miembros'),
            Tab(text: 'Sesiones'),
          ]),
          actions: [IconButton(icon: const Icon(Icons.refresh), onPressed: _load)],
        ),
        floatingActionButton: FloatingActionButton(
          onPressed: _showForm,
          child: const Icon(Icons.group_add),
        ),
        body: _loading
            ? const Center(child: CircularProgressIndicator())
            : TabBarView(controller: _tabs, children: [
                // Lista de grupos
                _grupos.isEmpty
                    ? EmptyState(icon: Icons.groups, title: 'Sin grupos', actionLabel: 'Crear grupo', onAction: _showForm)
                    : ListView.builder(
                        itemCount: _grupos.length,
                        itemBuilder: (_, i) {
                          final g = _grupos[i];
                          final selected = _grupoSel?['id'] == g['id'];
                          return ListTile(
                            selected: selected,
                            selectedColor: AppTheme.primary,
                            selectedTileColor: AppTheme.primary.withValues(alpha: 0.05),
                            leading: CircleAvatar(
                              backgroundColor: AppTheme.primary.withValues(alpha: 0.1),
                              child: const Icon(Icons.groups, color: AppTheme.primary, size: 18),
                            ),
                            title: Text(g['nombre'], style: const TextStyle(fontWeight: FontWeight.w600)),
                            subtitle: Text('${g['tipo']} · ${g['dia_reunion'] ?? 'Sin horario'}'),
                            trailing: g['lider_nombre'] != null
                                ? Text(g['lider_nombre'], style: const TextStyle(fontSize: 11))
                                : null,
                            onTap: () => _selectGrupo(g),
                          );
                        }),
                // Miembros del grupo seleccionado
                _grupoSel == null
                    ? const EmptyState(icon: Icons.people, title: 'Selecciona un grupo')
                    : Column(children: [
                        Container(
                          padding: const EdgeInsets.all(12),
                          color: AppTheme.primary.withValues(alpha: 0.05),
                          child: Row(children: [
                            const Icon(Icons.groups, color: AppTheme.primary, size: 16),
                            const SizedBox(width: 8),
                            Text(_grupoSel!['nombre'],
                                style: const TextStyle(fontWeight: FontWeight.w700, color: AppTheme.primary)),
                            const Spacer(),
                            Text('${_miembros.length} miembros',
                                style: const TextStyle(fontSize: 12)),
                          ]),
                        ),
                        Expanded(
                          child: _miembros.isEmpty
                              ? const EmptyState(icon: Icons.person_add, title: 'Sin miembros')
                              : ListView.builder(
                                  itemCount: _miembros.length,
                                  itemBuilder: (_, i) {
                                    final m = _miembros[i];
                                    return ListTile(
                                      leading: CircleAvatar(
                                        backgroundColor: Colors.teal.withValues(alpha: 0.1),
                                        child: Text((m['nombre'] as String).substring(0, 1),
                                            style: const TextStyle(color: Colors.teal, fontWeight: FontWeight.w700)),
                                      ),
                                      title: Text(m['nombre'], style: const TextStyle(fontWeight: FontWeight.w600)),
                                      subtitle: Text('Ingresó: ${m['fecha_ingreso']}'),
                                      trailing: Chip(label: Text(m['rol_en_grupo'] ?? 'miembro',
                                          style: const TextStyle(fontSize: 11))),
                                    );
                                  }),
                        ),
                      ]),
                // Sesiones
                _grupoSel == null
                    ? const EmptyState(icon: Icons.calendar_month, title: 'Selecciona un grupo')
                    : Column(children: [
                        Container(
                          padding: const EdgeInsets.all(12),
                          color: AppTheme.primary.withValues(alpha: 0.05),
                          child: Row(children: [
                            const Icon(Icons.calendar_month, color: AppTheme.primary, size: 16),
                            const SizedBox(width: 8),
                            Text(_grupoSel!['nombre'],
                                style: const TextStyle(fontWeight: FontWeight.w700, color: AppTheme.primary)),
                            const Spacer(),
                            Text('${_sesiones.length} sesiones',
                                style: const TextStyle(fontSize: 12)),
                          ]),
                        ),
                        Expanded(
                          child: _sesiones.isEmpty
                              ? const EmptyState(icon: Icons.event, title: 'Sin sesiones registradas')
                              : ListView.builder(
                                  itemCount: _sesiones.length,
                                  itemBuilder: (_, i) {
                                    final s = _sesiones[i];
                                    return ListTile(
                                      leading: CircleAvatar(
                                        backgroundColor: Colors.indigo.withValues(alpha: 0.1),
                                        child: const Icon(Icons.event, color: Colors.indigo, size: 18),
                                      ),
                                      title: Text(s['fecha'], style: const TextStyle(fontWeight: FontWeight.w600)),
                                      subtitle: s['tema'] != null ? Text(s['tema']) : null,
                                    );
                                  }),
                        ),
                      ]),
              ]),
      ),
    );
  }

  void _showForm() {
    final nombreCtrl = TextEditingController();
    String tipo = 'parroquial';
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setModalState) => Padding(
          padding: EdgeInsets.only(left: 16, right: 16, top: 16,
              bottom: MediaQuery.of(ctx).viewInsets.bottom + 16),
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
            const Text('Nuevo Grupo', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
            const SizedBox(height: 16),
            TextField(controller: nombreCtrl, decoration: const InputDecoration(labelText: 'Nombre del grupo *')),
            const SizedBox(height: 12),
            DropdownButtonFormField<String>(
              value: tipo,
              decoration: const InputDecoration(labelText: 'Tipo'),
              items: ['parroquial','catequesis','juvenil','coro','otro']
                  .map((t) => DropdownMenuItem(value: t, child: Text(t))).toList(),
              onChanged: (v) => setModalState(() => tipo = v!),
            ),
            const SizedBox(height: 20),
            SizedBox(width: double.infinity, child: ElevatedButton(
              onPressed: () async {
                if (nombreCtrl.text.isEmpty) return;
                await ApiService.createGrupo({'nombre': nombreCtrl.text, 'tipo': tipo});
                if (mounted) { Navigator.pop(context); _load(); }
              },
              child: const Text('Guardar'),
            )),
          ]),
        ),
      ),
    );
  }
}
