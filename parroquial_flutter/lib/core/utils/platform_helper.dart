import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';

class PlatformHelper {
  static bool get isWeb => kIsWeb;
  static bool get isMobile => !kIsWeb;
  static bool get isDesktop =>
      defaultTargetPlatform == TargetPlatform.macOS ||
      defaultTargetPlatform == TargetPlatform.windows ||
      defaultTargetPlatform == TargetPlatform.linux;

  /// Usa layout web si el ancho es >= 800px o si es web
  static bool useWebLayout(BuildContext context) {
    return kIsWeb || MediaQuery.of(context).size.width >= 800;
  }

  /// Breakpoints
  static bool isNarrow(BuildContext context) =>
      MediaQuery.of(context).size.width < 600;
  static bool isMedium(BuildContext context) =>
      MediaQuery.of(context).size.width >= 600 && MediaQuery.of(context).size.width < 1200;
  static bool isWide(BuildContext context) =>
      MediaQuery.of(context).size.width >= 1200;
}
