import 'package:flutter/material.dart';

class TheLastColors {
  static const bg = Color(0xFF050608);
  static const cardTop = Color(0xFF151822);
  static const cardBottom = Color(0xFF0E1017);
  static const lime = Color(0xFFA3FF12);
  static const emerald = Color(0xFF10B981);
  static const cyan = Color(0xFF2FD4FF);
  static const text = Color(0xFFF4F7FB);
  static const muted = Color(0xFF8B94A6);
  static const faint = Color(0xFF566072);
  static const danger = Color(0xFFFF6B6B);
  static const warn = Color(0xFFFFC24B);
  static const stroke = Color(0x1EFFFFFF);
}

class TheLastThemeOverride {
  static ThemeData applyLiquidGlass(ThemeData base) {
    final isDark = base.brightness == Brightness.dark;
    if (!isDark) return base;
    final scheme = base.colorScheme.copyWith(
      brightness: Brightness.dark,
      primary: TheLastColors.lime,
      onPrimary: const Color(0xFF0A1400),
      secondary: TheLastColors.emerald,
      onSecondary: const Color(0xFF04150F),
      tertiary: TheLastColors.cyan,
      surface: TheLastColors.bg,
      surfaceContainerLowest: TheLastColors.bg,
      surfaceContainerLow: TheLastColors.cardBottom,
      surfaceContainer: TheLastColors.cardTop,
      surfaceContainerHigh: const Color(0xFF1A1F2C),
      onSurface: TheLastColors.text,
      error: TheLastColors.danger,
      outline: TheLastColors.stroke,
    );
    return base.copyWith(
      colorScheme: scheme,
      scaffoldBackgroundColor: TheLastColors.bg,
      canvasColor: TheLastColors.bg,
      cardColor: TheLastColors.cardTop,
      dividerColor: const Color(0x14FFFFFF),
      appBarTheme: base.appBarTheme.copyWith(
        backgroundColor: Colors.transparent,
        surfaceTintColor: Colors.transparent,
        foregroundColor: TheLastColors.text,
        elevation: 0,
      ),
      cardTheme: base.cardTheme.copyWith(
        color: TheLastColors.cardTop,
        surfaceTintColor: Colors.transparent,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(22),
          side: const BorderSide(color: TheLastColors.stroke, width: 1),
        ),
      ),
      navigationBarTheme: base.navigationBarTheme.copyWith(
        backgroundColor: const Color(0xE60B0E15),
        surfaceTintColor: Colors.transparent,
        indicatorColor: const Color(0x29A3FF12),
      ),
      navigationRailTheme: base.navigationRailTheme.copyWith(
        backgroundColor: const Color(0xFF090C12),
        indicatorColor: const Color(0x29A3FF12),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: TheLastColors.lime,
          foregroundColor: const Color(0xFF0A1400),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          textStyle: const TextStyle(fontWeight: FontWeight.w800),
        ),
      ),
      snackBarTheme: const SnackBarThemeData(
        backgroundColor: Color(0xFF14181F),
        contentTextStyle: TextStyle(color: TheLastColors.text, fontWeight: FontWeight.w600),
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.all(Radius.circular(16))),
      ),
      dialogTheme: const DialogThemeData(
        backgroundColor: Color(0xFF0D1016),
        surfaceTintColor: Colors.transparent,
      ),
    );
  }
}

class GlassCard extends StatelessWidget {
  final Widget child;
  final EdgeInsetsGeometry padding;
  final double radius;
  final VoidCallback? onTap;
  final Color? borderColor;
  final Color? glow;
  const GlassCard({
    super.key,
    required this.child,
    this.padding = const EdgeInsets.all(16),
    this.radius = 24,
    this.onTap,
    this.borderColor,
    this.glow,
  });

  @override
  Widget build(BuildContext context) {
    final br = BorderRadius.circular(radius);
    return DecoratedBox(
      decoration: BoxDecoration(
        borderRadius: br,
        boxShadow: glow != null
            ? [BoxShadow(color: glow!.withValues(alpha: .20), blurRadius: 24, spreadRadius: -6)]
            : null,
      ),
      child: Material(
        color: Colors.transparent,
        borderRadius: br,
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onTap,
          borderRadius: br,
          splashColor: const Color(0x1FA3FF12),
          highlightColor: Colors.white.withValues(alpha: .04),
          child: Container(
            padding: padding,
            decoration: BoxDecoration(
              borderRadius: br,
              gradient: const LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [TheLastColors.cardTop, TheLastColors.cardBottom],
              ),
              border: Border.all(color: borderColor ?? TheLastColors.stroke, width: 1),
            ),
            child: child,
          ),
        ),
      ),
    );
  }
}

class WavesBackground extends StatelessWidget {
  final bool connected;
  const WavesBackground({super.key, required this.connected});

  @override
  Widget build(BuildContext context) {
    return RepaintBoundary(
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 500),
        decoration: BoxDecoration(
          gradient: RadialGradient(
            center: const Alignment(0, -0.35),
            radius: 0.95,
            colors: connected
                ? const [Color(0x28A3FF12), Color(0x1410B981), Color(0xFF050608)]
                : const [Color(0x182FD4FF), Color(0xFF07090D), Color(0xFF050608)],
          ),
        ),
      ),
    );
  }
}
