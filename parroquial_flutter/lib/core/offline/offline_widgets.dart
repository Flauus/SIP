import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'offline_provider.dart';

/// Banner rojo/verde que aparece en la parte superior cuando no hay conexión
class ConectividadBanner extends StatelessWidget {
  final Widget child;
  const ConectividadBanner({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    return Consumer<OfflineProvider>(
      builder: (_, provider, __) => Column(
        children: [
          if (!provider.isOnline)
            Material(
              color: Colors.red.shade700,
              child: SafeArea(
                bottom: false,
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
                  child: Row(
                    children: [
                      const Icon(Icons.wifi_off, color: Colors.white, size: 16),
                      const SizedBox(width: 8),
                      const Expanded(
                        child: Text(
                          'Sin conexión — los cambios se guardan localmente',
                          style: TextStyle(color: Colors.white, fontSize: 12),
                        ),
                      ),
                      if (provider.pendingCount > 0)
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                          decoration: BoxDecoration(
                            color: Colors.white24,
                            borderRadius: BorderRadius.circular(10),
                          ),
                          child: Text(
                            '${provider.pendingCount} pendientes',
                            style: const TextStyle(color: Colors.white, fontSize: 11),
                          ),
                        ),
                    ],
                  ),
                ),
              ),
            ),
          if (provider.isOnline && provider.syncing)
            Material(
              color: Colors.blue.shade600,
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
                child: Row(
                  children: [
                    const SizedBox(
                      width: 12,
                      height: 12,
                      child: CircularProgressIndicator(
                          strokeWidth: 1.5, color: Colors.white),
                    ),
                    const SizedBox(width: 8),
                    const Text('Sincronizando...',
                        style: TextStyle(color: Colors.white, fontSize: 12)),
                  ],
                ),
              ),
            ),
          Expanded(child: child),
        ],
      ),
    );
  }
}

/// Badge numérico para el ícono de sync en el AppBar/nav
class SyncBadge extends StatelessWidget {
  final Widget child;
  const SyncBadge({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    return Consumer<OfflineProvider>(
      builder: (_, provider, __) {
        if (provider.pendingCount == 0) return child;
        return Stack(
          clipBehavior: Clip.none,
          children: [
            child,
            Positioned(
              right: -4,
              top: -4,
              child: Container(
                padding: const EdgeInsets.all(3),
                decoration: const BoxDecoration(
                  color: Colors.red,
                  shape: BoxShape.circle,
                ),
                child: Text(
                  '${provider.pendingCount > 99 ? "99+" : provider.pendingCount}',
                  style: const TextStyle(
                      color: Colors.white, fontSize: 9, fontWeight: FontWeight.bold),
                ),
              ),
            ),
          ],
        );
      },
    );
  }
}

/// Chip pequeño "● Offline" o "● Online"
class ModoOfflineChip extends StatelessWidget {
  const ModoOfflineChip({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<OfflineProvider>(
      builder: (_, provider, __) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
        decoration: BoxDecoration(
          color: provider.isOnline
              ? Colors.green.withValues(alpha: 0.15)
              : Colors.red.withValues(alpha: 0.15),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: provider.isOnline ? Colors.green : Colors.red,
            width: 0.5,
          ),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              provider.isOnline ? Icons.circle : Icons.circle_outlined,
              size: 7,
              color: provider.isOnline ? Colors.green : Colors.red,
            ),
            const SizedBox(width: 4),
            Text(
              provider.isOnline ? 'Online' : 'Offline',
              style: TextStyle(
                fontSize: 11,
                color: provider.isOnline ? Colors.green.shade700 : Colors.red.shade700,
                fontWeight: FontWeight.w600,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
