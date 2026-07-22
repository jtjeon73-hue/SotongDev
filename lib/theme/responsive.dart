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

/// Close drawer fully, then navigate on the next frame so no barrier remains.
void navigateFromMenu(BuildContext context, String route) {
  final scaffold = Scaffold.maybeOf(context);
  final isOpen = scaffold?.isDrawerOpen ?? false;

  if (isOpen) {
    Navigator.of(context).pop();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!context.mounted) return;
      context.go(route);
    });
    return;
  }
  context.go(route);
}

/// Standard page vertical scroll for content screens (single primary scroll).
class PageScroll extends StatelessWidget {
  const PageScroll({
    super.key,
    required this.child,
    this.padding,
    this.maxWidth = 900,
  });

  final Widget child;
  final EdgeInsetsGeometry? padding;
  final double maxWidth;

  @override
  Widget build(BuildContext context) {
    final isMobile = Breakpoints.isMobile(context);
    return SingleChildScrollView(
      primary: true,
      physics: const AlwaysScrollableScrollPhysics(
        parent: ClampingScrollPhysics(),
      ),
      padding: padding ?? EdgeInsets.all(isMobile ? 16 : 24),
      child: Align(
        alignment: Alignment.topCenter,
        child: ConstrainedBox(
          constraints: BoxConstraints(maxWidth: maxWidth, minWidth: 0),
          child: child,
        ),
      ),
    );
  }
}
