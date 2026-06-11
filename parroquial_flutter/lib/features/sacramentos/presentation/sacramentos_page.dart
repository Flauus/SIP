import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../../core/network/api_service.dart';
import '../../../core/widgets/shared_widgets.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/offline/offline_widgets.dart';

class SacramentosPage extends StatefulWidget {
  const SacramentosPage({super.key});
  @override
  State<SacramentosPage> createState() => _SacramentosPageState();
}

class _SacramentosPageState extends State<SacramentosPage> {
  List _items = [];
  bool _loading = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() { _loading = true; _error = null; });
    try {
      // TODO: cargar datos de ApiService
      await Future.delayed(const Duration(milliseconds: 300));
      setState(() => _items = []);
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return ConectividadBanner(
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Sacramentos'),
          actions: [IconButton(icon: const Icon(Icons.refresh), onPressed: _load)],
        ),
        body: _loading
            ? const Center(child: CircularProgressIndicator())
            : _error != null
                ? Center(child: Column(mainAxisSize: MainAxisSize.min, children: [
                    const Icon(Icons.error_outline, size: 48, color: Colors.red),
                    const SizedBox(height: 8),
                    Text(_error!),
                    ElevatedButton(onPressed: _load, child: const Text('Reintentar')),
                  ]))
                : _items.isEmpty
                    ? EmptyState(
                        icon: Icons.church,
                        title: 'Sin registros en Sacramentos',
                        subtitle: 'Los datos aparecerán aquí',
                      )
                    : ListView.builder(
                        itemCount: _items.length,
                        itemBuilder: (_, i) => ListTile(
                          title: Text(_items[i].toString()),
                        ),
                      ),
      ),
    );
  }
}
