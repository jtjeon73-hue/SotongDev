import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

/// Shared layout breakpoints for SotongDev.
abstract final class Breakpoints {
  static const double mobile = 768;
  static const double tablet = 1100;

  static bool isMobile(BuildContext context) =>
      MediaQuery.sizeOf(context).width < mobile;

  static bool isTablet(BuildContext context) {
    final w = MediaQuery.sizeOf(context).width;
    return w >= mobile && w < tablet;
  }

  static bool isDesktop(BuildContext context) =>
      MediaQuery.sizeOf(context).width >= tablet;
}

/// Title text that avoids mid-word character stacking on narrow screens.
class CompactTitle extends StatelessWidget {
  const CompactTitle(
    this.text, {
    super.key,
    this.style,
    this.maxLines = 2,
    this.textAlign,
  });

  final String text;
  final TextStyle? style;
  final int maxLines;
  final TextAlign? textAlign;

  @override
  Widget build(BuildContext context) {
    return Text(
      text,
      style: style,
      maxLines: maxLines,
      overflow: TextOverflow.ellipsis,
      softWrap: true,
      textAlign: textAlign,
    );
  }
}

/// Close drawer (if open), navigate, and rely on KeyedSubtree scroll reset.
void navigateFromMenu(BuildContext context, String route) {
  final scaffold = Scaffold.maybeOf(context);
  if (scaffold?.isDrawerOpen ?? false) {
    Navigator.of(context).pop();
  }
  context.go(route);
}
