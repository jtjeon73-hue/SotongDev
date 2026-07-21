import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// CSS-like color constants for SotongDev brand.
abstract final class AppColors {
  static const deepNavy = Color(0xFF0B1D36);
  static const navyLight = Color(0xFF122847);
  static const navySurface = Color(0xFF1A3354);
  static const electricBlue = Color(0xFF1E6FFF);
  static const teal = Color(0xFF14B8A6);
  static const purple = Color(0xFF7C3AED);
  static const white = Color(0xFFFFFFFF);
  static const textPrimary = Color(0xFFF1F5F9);
  static const textSecondary = Color(0xFF94A3B8);
  static const textMuted = Color(0xFF64748B);
  static const border = Color(0xFF2A4365);
  static const success = Color(0xFF22C55E);
  static const warning = Color(0xFFF59E0B);
  static const error = Color(0xFFEF4444);
  static const sidebarBg = Color(0xFF081628);
  static const cardBg = Color(0xFF132A4A);
  static const overlay = Color(0xCC0B1D36);
}

abstract final class AppTheme {
  static TextTheme _buildTextTheme(TextTheme base) {
    final sans = GoogleFonts.plusJakartaSansTextTheme(base);
    final mono = GoogleFonts.jetBrainsMonoTextTheme(base);
    return sans.copyWith(
      displayLarge: sans.displayLarge?.copyWith(
        fontWeight: FontWeight.w700,
        letterSpacing: -0.5,
      ),
      headlineMedium: sans.headlineMedium?.copyWith(
        fontWeight: FontWeight.w700,
        letterSpacing: -0.3,
      ),
      titleLarge: sans.titleLarge?.copyWith(fontWeight: FontWeight.w600),
      titleMedium: sans.titleMedium?.copyWith(fontWeight: FontWeight.w600),
      bodyLarge: sans.bodyLarge?.copyWith(height: 1.6),
      bodyMedium: sans.bodyMedium?.copyWith(height: 1.55),
      labelLarge: sans.labelLarge?.copyWith(fontWeight: FontWeight.w600),
      labelSmall: mono.labelSmall?.copyWith(
        fontFamily: mono.labelSmall?.fontFamily,
        letterSpacing: 0.5,
      ),
    );
  }

  static ThemeData get dark {
    const colorScheme = ColorScheme.dark(
      primary: AppColors.electricBlue,
      onPrimary: AppColors.white,
      secondary: AppColors.teal,
      onSecondary: AppColors.white,
      tertiary: AppColors.purple,
      surface: AppColors.navySurface,
      onSurface: AppColors.textPrimary,
      error: AppColors.error,
      onError: AppColors.white,
      outline: AppColors.border,
    );

    final base = ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      colorScheme: colorScheme,
      scaffoldBackgroundColor: AppColors.deepNavy,
      dividerColor: AppColors.border,
      splashColor: AppColors.electricBlue.withValues(alpha: 0.12),
      highlightColor: AppColors.electricBlue.withValues(alpha: 0.08),
    );

    return base.copyWith(
      textTheme: _buildTextTheme(base.textTheme),
      appBarTheme: AppBarTheme(
        backgroundColor: AppColors.deepNavy,
        foregroundColor: AppColors.textPrimary,
        elevation: 0,
        scrolledUnderElevation: 0,
        titleTextStyle: GoogleFonts.plusJakartaSans(
          fontSize: 18,
          fontWeight: FontWeight.w600,
          color: AppColors.textPrimary,
        ),
      ),
      cardTheme: CardThemeData(
        color: AppColors.cardBg,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: const BorderSide(color: AppColors.border),
        ),
        margin: EdgeInsets.zero,
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: AppColors.navyLight,
        hintStyle: GoogleFonts.plusJakartaSans(color: AppColors.textMuted),
        contentPadding: const EdgeInsets.symmetric(
          horizontal: 16,
          vertical: 12,
        ),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(10),
          borderSide: const BorderSide(color: AppColors.border),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(10),
          borderSide: const BorderSide(color: AppColors.border),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(10),
          borderSide: const BorderSide(
            color: AppColors.electricBlue,
            width: 1.5,
          ),
        ),
      ),
      navigationRailTheme: const NavigationRailThemeData(
        backgroundColor: AppColors.sidebarBg,
        indicatorColor: AppColors.electricBlue,
        selectedIconTheme: IconThemeData(color: AppColors.white),
        unselectedIconTheme: IconThemeData(color: AppColors.textSecondary),
        labelType: NavigationRailLabelType.none,
      ),
      drawerTheme: const DrawerThemeData(backgroundColor: AppColors.sidebarBg),
      bottomNavigationBarTheme: BottomNavigationBarThemeData(
        backgroundColor: AppColors.sidebarBg,
        selectedItemColor: AppColors.electricBlue,
        unselectedItemColor: AppColors.textSecondary,
        type: BottomNavigationBarType.fixed,
        selectedLabelStyle: GoogleFonts.plusJakartaSans(fontSize: 11),
        unselectedLabelStyle: GoogleFonts.plusJakartaSans(fontSize: 11),
      ),
      chipTheme: ChipThemeData(
        backgroundColor: AppColors.navyLight,
        selectedColor: AppColors.electricBlue.withValues(alpha: 0.25),
        labelStyle: GoogleFonts.plusJakartaSans(
          color: AppColors.textPrimary,
          fontSize: 12,
        ),
        side: const BorderSide(color: AppColors.border),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
      ),
      listTileTheme: const ListTileThemeData(
        iconColor: AppColors.textSecondary,
        textColor: AppColors.textPrimary,
      ),
      progressIndicatorTheme: const ProgressIndicatorThemeData(
        color: AppColors.electricBlue,
        linearTrackColor: AppColors.border,
      ),
      snackBarTheme: SnackBarThemeData(
        backgroundColor: AppColors.navySurface,
        contentTextStyle: GoogleFonts.plusJakartaSans(
          color: AppColors.textPrimary,
        ),
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      ),
      tooltipTheme: TooltipThemeData(
        decoration: BoxDecoration(
          color: AppColors.navySurface,
          borderRadius: BorderRadius.circular(6),
          border: Border.all(color: AppColors.border),
        ),
        textStyle: GoogleFonts.plusJakartaSans(
          color: AppColors.textPrimary,
          fontSize: 12,
        ),
      ),
    );
  }

  static TextStyle codeStyle({double fontSize = 13, Color? color}) {
    return GoogleFonts.jetBrainsMono(
      fontSize: fontSize,
      height: 1.5,
      color: color ?? AppColors.textPrimary,
    );
  }

  static TextStyle uiSans({
    double fontSize = 14,
    FontWeight weight = FontWeight.w400,
  }) {
    return GoogleFonts.plusJakartaSans(
      fontSize: fontSize,
      fontWeight: weight,
      color: AppColors.textPrimary,
    );
  }
}
