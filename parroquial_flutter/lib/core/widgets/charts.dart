import 'dart:math';
import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

// ─── BAR CHART ───────────────────────────────────────────────────────────────

class ParroquialBarChart extends StatelessWidget {
  final List<BarData> data;
  final String? title;
  final double height;

  const ParroquialBarChart({
    super.key,
    required this.data,
    this.title,
    this.height = 200,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (title != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Text(title!,
                style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w700)),
          ),
        SizedBox(
          height: height,
          child: CustomPaint(
            painter: _BarChartPainter(data: data),
            size: Size.infinite,
          ),
        ),
      ],
    );
  }
}

class BarData {
  final String label;
  final double value;
  final Color? color;
  BarData(this.label, this.value, {this.color});
}

class _BarChartPainter extends CustomPainter {
  final List<BarData> data;
  _BarChartPainter({required this.data});

  @override
  void paint(Canvas canvas, Size size) {
    if (data.isEmpty) return;
    final maxVal = data.map((d) => d.value).reduce(max);
    if (maxVal == 0) return;

    final colors = [
      AppTheme.primary, AppTheme.secondary, AppTheme.accent,
      Colors.teal, Colors.pink, Colors.indigo,
    ];

    final barWidth = (size.width / data.length) * 0.6;
    final spacing = size.width / data.length;
    final textPainter = TextPainter(textDirection: TextDirection.ltr);
    final paint = Paint()..style = PaintingStyle.fill;

    for (var i = 0; i < data.length; i++) {
      final x = spacing * i + spacing * 0.2;
      final barH = (data[i].value / maxVal) * (size.height - 36);
      final y = size.height - 24 - barH;

      paint.color = (data[i].color ?? colors[i % colors.length]).withValues(alpha: 0.85);
      canvas.drawRRect(
        RRect.fromRectAndCorners(
          Rect.fromLTWH(x, y, barWidth, barH),
          topLeft: const Radius.circular(4),
          topRight: const Radius.circular(4),
        ),
        paint,
      );

      // Valor encima de la barra
      textPainter.text = TextSpan(
        text: data[i].value.toInt().toString(),
        style: const TextStyle(fontSize: 10, color: Colors.black87, fontWeight: FontWeight.w600),
      );
      textPainter.layout();
      textPainter.paint(canvas, Offset(x + barWidth / 2 - textPainter.width / 2, y - 14));

      // Label debajo
      textPainter.text = TextSpan(
        text: data[i].label.length > 6 ? data[i].label.substring(0, 6) : data[i].label,
        style: TextStyle(fontSize: 9, color: Colors.grey.shade600),
      );
      textPainter.layout();
      textPainter.paint(
          canvas, Offset(x + barWidth / 2 - textPainter.width / 2, size.height - 20));
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter old) => true;
}

// ─── DONUT CHART ─────────────────────────────────────────────────────────────

class ParroquialDonutChart extends StatelessWidget {
  final List<DonutData> data;
  final String? centerText;
  final double size;

  const ParroquialDonutChart({
    super.key,
    required this.data,
    this.centerText,
    this.size = 160,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        SizedBox(
          width: size,
          height: size,
          child: CustomPaint(
            painter: _DonutPainter(data: data, centerText: centerText),
          ),
        ),
        const SizedBox(width: 16),
        Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: data
              .map((d) => Padding(
                    padding: const EdgeInsets.symmetric(vertical: 3),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Container(
                            width: 10,
                            height: 10,
                            decoration: BoxDecoration(
                                color: d.color, borderRadius: BorderRadius.circular(2))),
                        const SizedBox(width: 6),
                        Text('${d.label} (${d.value.toInt()})',
                            style: const TextStyle(fontSize: 11)),
                      ],
                    ),
                  ))
              .toList(),
        ),
      ],
    );
  }
}

class DonutData {
  final String label;
  final double value;
  final Color color;
  DonutData(this.label, this.value, this.color);
}

class _DonutPainter extends CustomPainter {
  final List<DonutData> data;
  final String? centerText;
  _DonutPainter({required this.data, this.centerText});

  @override
  void paint(Canvas canvas, Size size) {
    final total = data.fold(0.0, (s, d) => s + d.value);
    if (total == 0) return;

    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2 - 8;
    const strokeWidth = 28.0;
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = strokeWidth
      ..strokeCap = StrokeCap.butt;

    double startAngle = -pi / 2;
    for (final d in data) {
      final sweep = (d.value / total) * 2 * pi;
      paint.color = d.color;
      canvas.drawArc(
          Rect.fromCircle(center: center, radius: radius - strokeWidth / 2),
          startAngle, sweep, false, paint);
      startAngle += sweep;
    }

    if (centerText != null) {
      final tp = TextPainter(
        text: TextSpan(
          text: centerText,
          style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700, color: Colors.black87),
        ),
        textDirection: TextDirection.ltr,
        textAlign: TextAlign.center,
      );
      tp.layout(maxWidth: radius);
      tp.paint(canvas, center - Offset(tp.width / 2, tp.height / 2));
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter old) => true;
}

// ─── LINE CHART ──────────────────────────────────────────────────────────────

class ParroquialLineChart extends StatelessWidget {
  final List<LineData> series;
  final String? title;
  final double height;

  const ParroquialLineChart({
    super.key,
    required this.series,
    this.title,
    this.height = 200,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (title != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Text(title!,
                style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w700)),
          ),
        SizedBox(
          height: height,
          child: CustomPaint(
            painter: _LinePainter(series: series),
            size: Size.infinite,
          ),
        ),
      ],
    );
  }
}

class LineData {
  final String label;
  final List<double> values;
  final Color color;
  LineData(this.label, this.values, this.color);
}

class _LinePainter extends CustomPainter {
  final List<LineData> series;
  _LinePainter({required this.series});

  @override
  void paint(Canvas canvas, Size size) {
    if (series.isEmpty || series.first.values.isEmpty) return;

    final allValues = series.expand((s) => s.values).toList();
    final maxVal = allValues.reduce(max);
    final minVal = allValues.reduce(min);
    final range = (maxVal - minVal).clamp(1.0, double.infinity);
    final n = series.first.values.length;

    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.5
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;

    final dotPaint = Paint()..style = PaintingStyle.fill;
    final gridPaint = Paint()
      ..color = Colors.grey.shade200
      ..strokeWidth = 0.8;

    // Líneas de cuadrícula
    for (int i = 0; i <= 4; i++) {
      final y = size.height * 0.05 + (size.height * 0.85) * (1 - i / 4);
      canvas.drawLine(Offset(0, y), Offset(size.width, y), gridPaint);
    }

    // Series
    for (final s in series) {
      paint.color = s.color;
      dotPaint.color = s.color;
      final path = Path();
      for (int i = 0; i < s.values.length; i++) {
        final x = n == 1 ? size.width / 2 : size.width * i / (n - 1);
        final y = size.height * 0.05 +
            size.height * 0.85 * (1 - (s.values[i] - minVal) / range);
        if (i == 0) path.moveTo(x, y); else path.lineTo(x, y);
      }
      canvas.drawPath(path, paint);

      // Puntos
      for (int i = 0; i < s.values.length; i++) {
        final x = n == 1 ? size.width / 2 : size.width * i / (n - 1);
        final y = size.height * 0.05 +
            size.height * 0.85 * (1 - (s.values[i] - minVal) / range);
        canvas.drawCircle(Offset(x, y), 4, dotPaint);
        canvas.drawCircle(Offset(x, y), 4, Paint()..color = Colors.white..style = PaintingStyle.stroke..strokeWidth = 1.5);
      }
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter old) => true;
}
