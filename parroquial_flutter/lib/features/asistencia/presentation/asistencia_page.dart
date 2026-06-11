import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../../core/network/api_service.dart';
import '../../../core/offline/offline_provider.dart';
import '../../../core/offline/offline_db.dart';
import '../../../core/offline/offline_widgets.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/theme/app_theme.dart';

class AsistenciaPage extends StatefulWidget {
  const AsistenciaPage({super.key});
  @override
  State<AsistenciaPage> createState() => _AsistenciaPageState();
}

class _AsistenciaPageState extends State<AsistenciaPage> {
  List _grupos = [];
  Map? _grupoSel;
  List _sesiones = [];
  Map? _sesionSel;
  List<_RegistroAsistencia> _registros = [];
  bool _loading = false;
  bool _guardando = false;

  @override
  void initState() {
    super.initState();
    _loadGrupos();
  }

  Future<void> _loadGrupos() async {
    final offline = context.read<OfflineProvider>();
    setState(() => _loading = true);
    try {
      if (offline.isOnline) {
        final data = await ApiService.getGrupos(activo: true, size: 100);
        final grupos = List<Map<String, dynamic>>.from(data['items']);
        await OfflineDb.cacheGrupos(grupos);
        setState(() => _grupos = grupos);
      } else {
        final grupos = await OfflineDb.getGruposLocales();
        setState(() => _grupos = grupos);
      }
    } finally {
      setState(() => _loading = false);
    }
  }

  Future<void> _loadSesiones(Map grupo) async {
    final offline = context.read<OfflineProvider>();
    setState(() { _sesiones = []; _sesionSel = null; _registros = []; });
    if (!offline.isOnline) {
      showErrorSnack(context, 'Sin conexión — selecciona una sesión existente');
      return;
    }
    try {
      final sesiones = await ApiService.getSesionesGrupo(grupo['id']);
      setState(() => _sesiones = sesiones);
    } catch (e) {
      showErrorSnack(context, 'Error: $e');
    }
  }

  Future<void> _loadMiembros(Map sesion) async {
    final offline = context.read<OfflineProvider>();
    setState(() => _loading = true);
    try {
      List miembros;
      if (offline.isOnline) {
        miembros = await ApiService.getMiembrosGrupo(_grupoSel!['id']);
        await OfflineDb.cacheFeligreses(
            miembros.map((m) => {'id': m['feligres_id'], 'nombre': m['nombre'].split(' ').first,
              'apellidos': m['nombre'].split(' ').skip(1).join(' '),
              'activo': true, 'creado_en': ''}).toList());
      } else {
        miembros = await OfflineDb.getFeligresLocales();
      }
      setState(() {
        _registros = miembros.map((m) => _RegistroAsistencia(
          feligresId: m['feligres_id'] ?? m['id'],
          nombre: m['nombre'] ?? '',
          presente: true,
        )).toList();
      });
    } finally {
      setState(() => _loading = false);
    }
  }

  Future<void> _guardar() async {
    if (_sesionSel == null || _registros.isEmpty) return;
    final offline = context.read<OfflineProvider>();
    setState(() => _guardando = true);
    try {
      final registros = _registros.map((r) => {
        'sesion_id': _sesionSel!['id'],
        'feligres_id': r.feligresId,
        'presente': r.presente,
        'justificada': r.justificada,
        'nota': r.nota,
      }).toList();

      if (offline.isOnline) {
        await ApiService.registrarAsistenciaBulk(_sesionSel!['id'], registros);
        if (mounted) showSuccessSnack(context, 'Asistencia registrada en servidor');
      } else {
        for (final r in registros) {
          await OfflineDb.saveAsistenciaOffline(r);
        }
        await offline.enqueue('asistencias', 'BULK', {'sesion_id': _sesionSel!['id'], 'registros': registros});
        if (mounted) showSuccessSnack(context, 'Guardado offline — se sincronizará al reconectar');
      }
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally {
      setState(() => _guardando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Asistencia'),
          actions: [
            const Padding(
              padding: EdgeInsets.symmetric(horizontal: 8),
              child: ModoOfflineChip(),
            ),
          ],
        ),
        body: Column(
          children: [
            // Selector grupo
            Padding(
              padding: const EdgeInsets.all(12),
              child: DropdownButtonFormField<Map>(
                decoration: const InputDecoration(labelText: 'Grupo'),
                value: _grupoSel,
                items: _grupos.map((g) => DropdownMenuItem<Map>(
                  value: g,
                  child: Text(g['nombre'] ?? ''),
                )).toList(),
                onChanged: (g) {
                  setState(() => _grupoSel = g);
                  if (g != null) _loadSesiones(g);
                },
              ),
            ),
            // Selector sesión
            if (_sesiones.isNotEmpty)
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 12),
                child: DropdownButtonFormField<Map>(
                  decoration: const InputDecoration(labelText: 'Sesión'),
                  value: _sesionSel,
                  items: _sesiones.map((s) => DropdownMenuItem<Map>(
                    value: s,
                    child: Text('${s['fecha']}${s['tema'] != null ? " — ${s['tema']}" : ""}'),
                  )).toList(),
                  onChanged: (s) {
                    setState(() => _sesionSel = s);
                    if (s != null) _loadMiembros(s);
                  },
                ),
              ),
            const Divider(),
            // Lista asistencia
            Expanded(
              child: _loading
                  ? const Center(child: CircularProgressIndicator())
                  : _registros.isEmpty
                      ? const EmptyState(
                          icon: Icons.check_circle_outline,
                          title: 'Selecciona un grupo y sesión',
                          subtitle: 'La lista de miembros aparecerá aquí',
                        )
                      : ListView.builder(
                          itemCount: _registros.length,
                          itemBuilder: (_, i) {
                            final r = _registros[i];
                            return ListTile(
                              leading: CircleAvatar(
                                backgroundColor: r.presente
                                    ? AppTheme.success.withValues(alpha: 0.1)
                                    : Colors.red.withValues(alpha: 0.1),
                                child: Icon(
                                  r.presente ? Icons.check : Icons.close,
                                  color: r.presente ? AppTheme.success : Colors.red,
                                  size: 20,
                                ),
                              ),
                              title: Text(r.nombre,
                                  style: const TextStyle(fontWeight: FontWeight.w600)),
                              subtitle: r.justificada
                                  ? const Text('Justificada',
                                      style: TextStyle(fontSize: 11, color: Colors.orange))
                                  : null,
                              trailing: Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  Switch(
                                    value: r.presente,
                                    onChanged: (v) =>
                                        setState(() => _registros[i].presente = v),
                                    activeColor: AppTheme.success,
                                  ),
                                ],
                              ),
                              onLongPress: () => _editarNota(i),
                            );
                          },
                        ),
            ),
            if (_registros.isNotEmpty)
              Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Text(
                          '${_registros.where((r) => r.presente).length} presentes  ·  '
                          '${_registros.where((r) => !r.presente).length} ausentes',
                          style: TextStyle(color: Colors.grey.shade600, fontSize: 13),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton.icon(
                        onPressed: _guardando ? null : _guardar,
                        icon: _guardando
                            ? const SizedBox(
                                width: 18, height: 18,
                                child: CircularProgressIndicator(
                                    strokeWidth: 2, color: Colors.white))
                            : const Icon(Icons.save),
                        label: const Text('Guardar asistencia'),
                      ),
                    ),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }

  void _editarNota(int i) {
    final ctrl = TextEditingController(text: _registros[i].nota);
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: Text('Nota — ${_registros[i].nombre}'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            CheckboxListTile(
              title: const Text('Ausencia justificada'),
              value: _registros[i].justificada,
              onChanged: (v) => setState(() => _registros[i].justificada = v ?? false),
            ),
            TextField(
              controller: ctrl,
              decoration: const InputDecoration(labelText: 'Nota'),
              maxLines: 2,
            ),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancelar')),
          ElevatedButton(
            onPressed: () {
              setState(() => _registros[i].nota = ctrl.text);
              Navigator.pop(context);
            },
            child: const Text('Guardar'),
          ),
        ],
      ),
    );
  }
}

class _RegistroAsistencia {
  final int feligresId;
  final String nombre;
  bool presente;
  bool justificada;
  String? nota;

  _RegistroAsistencia({
    required this.feligresId,
    required this.nombre,
    this.presente = true,
    this.justificada = false,
    this.nota,
  });
}
