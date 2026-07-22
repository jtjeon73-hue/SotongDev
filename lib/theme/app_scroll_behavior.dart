import 'package:flutter/foundation.dart';
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';

/// Ensures touch, mouse, stylus and trackpad can drag-scroll on Flutter Web.
class AppScrollBehavior extends MaterialScrollBehavior {
  const AppScrollBehavior();

  @override
  Set<PointerDeviceKind> get dragDevices => const {
    PointerDeviceKind.touch,
    PointerDeviceKind.mouse,
    PointerDeviceKind.stylus,
    PointerDeviceKind.trackpad,
  };

  @override
  ScrollPhysics getScrollPhysics(BuildContext context) {
    // Clamping is more predictable for Flutter Web + mobile browsers.
    if (kIsWeb) {
      return const ClampingScrollPhysics(
        parent: AlwaysScrollableScrollPhysics(),
      );
    }
    return super.getScrollPhysics(context);
  }

  @override
  Widget buildScrollbar(
    BuildContext context,
    Widget child,
    ScrollableDetails details,
  ) {
    // Hide always-on scrollbars on narrow/touch layouts; keep content scrollable.
    final width = MediaQuery.sizeOf(context).width;
    if (width < 768) return child;
    return super.buildScrollbar(context, child, details);
  }
}
