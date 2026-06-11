import 'package:flutter/foundation.dart';
import '../network/api_service.dart';

class StatsProvider extends ChangeNotifier {
  Map<String, dynamic>? _dashboard;
  List _sacramentosDistribucion = [];
  List _tendenciaFinanciera = [];
  List _promedioAsistencia = [];
  bool _loading = false;
  String? _error;

  Map<String, dynamic>? get dashboard => _dashboard;
  List get sacramentosDistribucion => _sacramentosDistribucion;
  List get tendenciaFinanciera => _tendenciaFinanciera;
  List get promedioAsistencia => _promedioAsistencia;
  bool get loading => _loading;
  String? get error => _error;

  Future<void> loadAll() async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      final results = await Future.wait([
        ApiService.getDashboard(),
        ApiService.getDistribucionSacramentos(),
        ApiService.getTendenciaFinanciera(meses: 6),
        ApiService.getPromedioAsistencia(),
      ]);

      _dashboard = results[0] as Map<String, dynamic>;
      _sacramentosDistribucion = results[1] as List;
      _tendenciaFinanciera = results[2] as List;
      _promedioAsistencia = results[3] as List;
    } catch (e) {
      _error = 'Error cargando estadísticas: $e';
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  Future<void> refreshDashboard() async {
    try {
      _dashboard = await ApiService.getDashboard();
      notifyListeners();
    } catch (_) {}
  }
}
