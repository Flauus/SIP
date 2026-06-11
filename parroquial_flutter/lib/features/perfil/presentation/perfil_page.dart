import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import '../../../core/providers/auth_provider.dart';
import '../../../core/network/api_service.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/offline/offline_widgets.dart';
import '../../../core/theme/app_theme.dart';

class PerfilPage extends StatefulWidget {
  const PerfilPage({super.key});
  @override
  State<PerfilPage> createState() => _PerfilPageState();
}

class _PerfilPageState extends State<PerfilPage> {
  bool _changingPassword = false;
  final _passForm = GlobalKey<FormState>();
  final _actualCtrl = TextEditingController();
  final _nuevoCtrl = TextEditingController();
  final _confirmCtrl = TextEditingController();
  bool _obscureActual = true;
  bool _obscureNuevo = true;
  bool _saving = false;

  @override
  void dispose() {
    _actualCtrl.dispose();
    _nuevoCtrl.dispose();
    _confirmCtrl.dispose();
    super.dispose();
  }

  Future<void> _changePassword() async {
    if (!_passForm.currentState!.validate()) return;
    setState(() => _saving = true);
    try {
      await ApiService.changePassword(_actualCtrl.text, _nuevoCtrl.text);
      if (mounted) {
        showSuccessSnack(context, 'Contraseña actualizada correctamente');
        setState(() {
          _changingPassword = false;
          _actualCtrl.clear();
          _nuevoCtrl.clear();
          _confirmCtrl.clear();
        });
      }
    } catch (e) {
      if (mounted) showErrorSnack(context, 'Error: $e');
    } finally {
      setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final user = auth.user;
    if (user == null) {
      return Scaffold(
        appBar: AppBar(title: const Text('Mi Perfil')),
        body: const Center(child: CircularProgressIndicator()),
      );
    }

    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(title: const Text('Mi Perfil')),
        body: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Avatar + info
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(20),
                  child: Row(
                    children: [
                      CircleAvatar(
                        radius: 36,
                        backgroundColor: AppTheme.primary.withValues(alpha: 0.15),
                        child: Text(
                          user.nombre.substring(0, 1).toUpperCase(),
                          style: const TextStyle(
                              fontSize: 32,
                              color: AppTheme.primary,
                              fontWeight: FontWeight.w700),
                        ),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(user.nombreCompleto,
                                style: const TextStyle(
                                    fontSize: 20, fontWeight: FontWeight.w700)),
                            const SizedBox(height: 4),
                            Text(user.email,
                                style: TextStyle(
                                    color: Colors.grey.shade600, fontSize: 14)),
                            const SizedBox(height: 6),
                            Container(
                              padding: const EdgeInsets.symmetric(
                                  horizontal: 10, vertical: 4),
                              decoration: BoxDecoration(
                                color: AppTheme.primary.withValues(alpha: 0.1),
                                borderRadius: BorderRadius.circular(12),
                              ),
                              child: Text(
                                user.rol.toUpperCase(),
                                style: const TextStyle(
                                    fontSize: 11,
                                    color: AppTheme.primary,
                                    fontWeight: FontWeight.w700,
                                    letterSpacing: 0.5),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 16),

              // Permisos según rol
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('Permisos de acceso',
                          style: TextStyle(
                              fontSize: 15, fontWeight: FontWeight.w700)),
                      const SizedBox(height: 12),
                      _permiso('Ver feligreses', true),
                      _permiso('Registrar/editar feligreses',
                          user.hasRole(['admin', 'parroco', 'secretaria'])),
                      _permiso('Gestionar sacramentos',
                          user.hasRole(['admin', 'parroco', 'secretaria'])),
                      _permiso('Gestionar finanzas',
                          user.hasRole(['admin', 'parroco', 'secretaria'])),
                      _permiso('Control de catequesis',
                          user.hasRole(
                              ['admin', 'parroco', 'secretaria', 'catequista'])),
                      _permiso('Firmar actas / emitir constancias',
                          user.hasRole(['admin', 'parroco'])),
                      _permiso('Administración y usuarios',
                          user.hasRole(['admin'])),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 16),

              // Cambiar contraseña
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          const Text('Seguridad',
                              style: TextStyle(
                                  fontSize: 15, fontWeight: FontWeight.w700)),
                          TextButton.icon(
                            onPressed: () => setState(
                                () => _changingPassword = !_changingPassword),
                            icon: Icon(_changingPassword
                                ? Icons.close
                                : Icons.lock_reset),
                            label: Text(_changingPassword
                                ? 'Cancelar'
                                : 'Cambiar contraseña'),
                          ),
                        ],
                      ),
                      if (_changingPassword) ...[
                        const SizedBox(height: 12),
                        Form(
                          key: _passForm,
                          child: Column(
                            children: [
                              TextFormField(
                                controller: _actualCtrl,
                                obscureText: _obscureActual,
                                decoration: InputDecoration(
                                  labelText: 'Contraseña actual',
                                  prefixIcon:
                                      const Icon(Icons.lock_outline),
                                  suffixIcon: IconButton(
                                    icon: Icon(_obscureActual
                                        ? Icons.visibility
                                        : Icons.visibility_off),
                                    onPressed: () => setState(() =>
                                        _obscureActual = !_obscureActual),
                                  ),
                                ),
                                validator: (v) =>
                                    v == null || v.isEmpty ? 'Requerido' : null,
                              ),
                              const SizedBox(height: 12),
                              TextFormField(
                                controller: _nuevoCtrl,
                                obscureText: _obscureNuevo,
                                decoration: InputDecoration(
                                  labelText: 'Nueva contraseña',
                                  prefixIcon: const Icon(Icons.lock),
                                  suffixIcon: IconButton(
                                    icon: Icon(_obscureNuevo
                                        ? Icons.visibility
                                        : Icons.visibility_off),
                                    onPressed: () => setState(() =>
                                        _obscureNuevo = !_obscureNuevo),
                                  ),
                                ),
                                validator: (v) {
                                  if (v == null || v.isEmpty)
                                    return 'Requerido';
                                  if (v.length < 6)
                                    return 'Mínimo 6 caracteres';
                                  return null;
                                },
                              ),
                              const SizedBox(height: 12),
                              TextFormField(
                                controller: _confirmCtrl,
                                obscureText: true,
                                decoration: const InputDecoration(
                                  labelText: 'Confirmar nueva contraseña',
                                  prefixIcon: Icon(Icons.lock_clock),
                                ),
                                validator: (v) {
                                  if (v != _nuevoCtrl.text)
                                    return 'Las contraseñas no coinciden';
                                  return null;
                                },
                              ),
                              const SizedBox(height: 16),
                              SizedBox(
                                width: double.infinity,
                                child: ElevatedButton(
                                  onPressed:
                                      _saving ? null : _changePassword,
                                  child: _saving
                                      ? const SizedBox(
                                          height: 20,
                                          width: 20,
                                          child: CircularProgressIndicator(
                                              strokeWidth: 2,
                                              color: Colors.white))
                                      : const Text('Actualizar contraseña'),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 16),

              // Estado de conexión
              const Card(
                child: Padding(
                  padding: EdgeInsets.all(16),
                  child: Row(
                    children: [
                      Icon(Icons.wifi, color: AppTheme.primary),
                      SizedBox(width: 12),
                      Expanded(
                        child: Text('Estado de conexión',
                            style: TextStyle(
                                fontSize: 14,
                                fontWeight: FontWeight.w600)),
                      ),
                      ModoOfflineChip(),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 16),

              // Cerrar sesión
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  onPressed: () async {
                    final ok = await showConfirmDialog(context,
                        title: 'Cerrar sesión',
                        content: '¿Deseas cerrar tu sesión?',
                        confirmLabel: 'Cerrar sesión',
                        confirmColor: Colors.red);
                    if (ok && mounted) {
                      await context.read<AuthProvider>().logout();
                      if (mounted) context.go('/login');
                    }
                  },
                  icon: const Icon(Icons.logout, color: Colors.red),
                  label: const Text('Cerrar sesión',
                      style: TextStyle(color: Colors.red)),
                  style: OutlinedButton.styleFrom(
                      side: const BorderSide(color: Colors.red),
                      padding:
                          const EdgeInsets.symmetric(vertical: 14)),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _permiso(String label, bool permitido) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 3),
        child: Row(
          children: [
            Icon(
              permitido ? Icons.check_circle : Icons.cancel,
              size: 16,
              color: permitido ? AppTheme.success : Colors.grey.shade400,
            ),
            const SizedBox(width: 8),
            Text(label,
                style: TextStyle(
                    fontSize: 13,
                    color: permitido
                        ? Colors.black87
                        : Colors.grey.shade400)),
          ],
        ),
      );
}
