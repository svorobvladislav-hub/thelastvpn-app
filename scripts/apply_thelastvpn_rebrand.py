#!/usr/bin/env python3
import os
import re
import glob
import shutil

APP_NAME = "The Last VPN"
APP_ID = "vpn." + "thelast." + "app"
URL_SCHEME = "thelastvpn"
BOT_URL = "https://" + "t." + "me/TheLastVpn_bot"
CHANNEL_URL = "https://" + "t." + "me/THE_LAST_VPN_OFFICIAL"
WEB_URL = "https://" + "thelastvpn.svorob-4vladislav." + "workers." + "dev"

POWER_BUTTON_DART = """import 'dart:math';
import 'package:material_ui/material_ui.dart';

enum TheLastConnState { off, busy, on, error }

class TheLastPowerButton extends StatefulWidget {
  final TheLastConnState state;
  final String title;
  final String subtitle;
  final VoidCallback onTap;
  final VoidCallback? onLongPress;
  final VoidCallback? onErrorTap;

  const TheLastPowerButton({
    super.key,
    required this.state,
    required this.title,
    required this.subtitle,
    required this.onTap,
    this.onLongPress,
    this.onErrorTap,
  });

  @override
  State<TheLastPowerButton> createState() => _TheLastPowerButtonState();
}

class _TheLastPowerButtonState extends State<TheLastPowerButton>
    with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 2400),
  )..repeat();
  bool _pressed = false;

  static const _lime = Color(0xFFA3FF12);
  static const _emerald = Color(0xFF10B981);
  static const _cyan = Color(0xFF2FD4FF);
  static const _danger = Color(0xFFFF4D6D);
  static const _muted = Color(0xFF8C97AB);
  static const _stroke = Color(0x28FFFFFF);

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  Color get _accent => switch (widget.state) {
        TheLastConnState.on || TheLastConnState.busy => _lime,
        TheLastConnState.error => _danger,
        TheLastConnState.off => _muted,
      };

  @override
  Widget build(BuildContext context) {
    final isOn = widget.state == TheLastConnState.on;
    final isBusy = widget.state == TheLastConnState.busy;
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        GestureDetector(
          onTapDown: (_) => setState(() => _pressed = true),
          onTapCancel: () => setState(() => _pressed = false),
          onTapUp: (_) {
            setState(() => _pressed = false);
            widget.onTap();
          },
          onLongPress: widget.onLongPress,
          child: AnimatedScale(
            scale: _pressed ? 0.955 : 1.0,
            duration: const Duration(milliseconds: 160),
            curve: Curves.easeOut,
            child: SizedBox(
              width: 256,
              height: 256,
              child: AnimatedBuilder(
                animation: _c,
                builder: (_, __) => CustomPaint(
                  painter: _LiquidRingPainter(t: _c.value, state: widget.state),
                  child: Center(
                    child: Container(
                      width: 152,
                      height: 152,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        gradient: LinearGradient(
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                          colors: isOn
                              ? [_lime.withValues(alpha: 0.20), _emerald.withValues(alpha: 0.12)]
                              : isBusy
                                  ? [_cyan.withValues(alpha: 0.16), _lime.withValues(alpha: 0.08)]
                                  : const [Color(0x18FFFFFF), Color(0x08FFFFFF)],
                        ),
                        border: Border.all(
                          color: isOn
                              ? _lime.withValues(alpha: 0.65)
                              : isBusy
                                  ? _cyan.withValues(alpha: 0.50)
                                  : _stroke,
                          width: 1.4,
                        ),
                        boxShadow: isOn
                            ? [BoxShadow(color: _lime.withValues(alpha: 0.26), blurRadius: 44)]
                            : isBusy
                                ? [BoxShadow(color: _cyan.withValues(alpha: 0.20), blurRadius: 36)]
                                : null,
                      ),
                      child: Icon(
                        Icons.power_settings_new_rounded,
                        size: 56,
                        color: isBusy ? _lime.withValues(alpha: 0.90) : _accent,
                      ),
                    ),
                  ),
                ),
              ),
            ),
          ),
        ),
        const SizedBox(height: 16),
        Text(
          widget.title,
          style: TextStyle(
            fontSize: 22,
            fontWeight: FontWeight.w800,
            letterSpacing: -0.2,
            color: isOn ? _lime : const Color(0xFFF3F6FC),
          ),
        ),
        const SizedBox(height: 6),
        Text(
          widget.subtitle,
          style: const TextStyle(fontSize: 13, color: _muted),
        ),
        if (widget.onErrorTap != null) ...[
          const SizedBox(height: 10),
          TextButton(
            onPressed: widget.onErrorTap,
            child: const Text(
              'Подробнее об ошибке',
              style: TextStyle(color: _danger, fontSize: 13),
            ),
          ),
        ],
      ],
    );
  }
}

class _LiquidRingPainter extends CustomPainter {
  final double t;
  final TheLastConnState state;
  _LiquidRingPainter({required this.t, required this.state});
  static const int n = 24;
  static const _lime = Color(0xFFA3FF12);
  static const _emerald = Color(0xFF10B981);
  static const _danger = Color(0xFFFF4D6D);

  @override
  void paint(Canvas canvas, Size size) {
    final center = size.center(Offset.zero);
    final radius = size.width / 2 - 10;
    final rect = Rect.fromCircle(center: center, radius: radius);
    const sweep = 2 * pi / n;
    const gap = 0.055;
    if (state == TheLastConnState.on) {
      final breath = 0.72 + 0.28 * sin(t * 2 * pi);
      canvas.drawCircle(
        center,
        radius,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 8
          ..color = _lime.withValues(alpha: 0.20 * breath)
          ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 16),
      );
    }
    for (var i = 0; i < n; i++) {
      final start = -pi / 2 + i * sweep + gap / 2;
      Color color;
      double width = 6.5;
      switch (state) {
        case TheLastConnState.on:
          final breath = 0.72 + 0.28 * sin(t * 2 * pi);
          color = Color.lerp(_lime, _emerald, i / (n - 1))!.withValues(alpha: 0.58 + 0.38 * breath);
          width = 7.0;
        case TheLastConnState.busy:
          final head = t * n;
          var d = (head - i) % n;
          if (d < 0) d += n;
          final intensity = (1 - d / 8.5).clamp(0.0, 1.0);
          color = Color.lerp(
            const Color(0x18FFFFFF),
            Color.lerp(_emerald, _lime, intensity)!,
            intensity,
          )!;
          width = 6.5 + intensity * 1.6;
        case TheLastConnState.error:
          color = _danger.withValues(alpha: 0.50);
        case TheLastConnState.off:
          color = const Color(0xFFFFFFFF).withValues(alpha: 0.11 + 0.03 * sin(i * 1.3));
      }
      canvas.drawArc(
        rect,
        start,
        sweep - gap,
        false,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = width
          ..strokeCap = StrokeCap.round
          ..color = color,
      );
    }
  }

  @override
  bool shouldRepaint(_LiquidRingPainter old) => old.t != t || old.state != state;
}
"""


def patch_file(path, fn, label):
    if not os.path.exists(path):
        print(f"[SKIP] {label}: {path} not found")
        return False
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        old = "".join(f)
    new = fn(old)
    if new != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"[OK]   {label}: {path}")
        return True
    print(f"[SAME] {label}: {path}")
    return False


def write_power_button():
    os.makedirs("lib/features/thelastvpn", exist_ok=True)
    with open("lib/features/thelastvpn/thelast_power_button.dart", "w", encoding="utf-8") as f:
        f.write(POWER_BUTTON_DART)
    print("[OK]   Wrote lib/features/thelastvpn/thelast_power_button.dart")


def patch_connection_button(text):
    imp = "import 'package:hiddify/features/thelastvpn/thelast_power_button.dart';"
    if imp not in text:
        text = imp + "\n" + text
    if "TheLastPowerButton(" not in text and "return button;" in text:
        replacement = (
            "final _unusedBtn = button;\n"
            "    return TheLastPowerButton(\n"
            "      state: switch (look) {\n"
            "        _Look.connected => TheLastConnState.on,\n"
            "        _Look.connecting || _Look.waiting || _Look.hotReloading || _Look.disconnecting => TheLastConnState.busy,\n"
            "        _Look.failed || _Look.noProxies => TheLastConnState.error,\n"
            "        _ => TheLastConnState.off,\n"
            "      },\n"
            "      title: label.isEmpty ? 'The Last VPN' : label,\n"
            "      subtitle: hint ?? (look == _Look.connected ? 'Защищённое соединение · The Last VPN' : 'Нажмите, чтобы включить VPN'),\n"
            "      onTap: onTap ?? () {},\n"
            "      onLongPress: holdToStop ? stop : null,\n"
            "      onErrorTap: failure == null ? null : () => ref." + "read(dialogNotifierProvider.notifier).showCustomAlertFromErr(failure.present(t)),\n"
            "    );"
        )
        text = text.replace("return button;", replacement, 1)
    return text


def patch_translations():
    for path in glob.glob("assets/translations/*.i18n.json"):
        patch_file(
            path,
            lambda t: t.replace('"appTitle": "Hiddify"', f'"appTitle": "{APP_NAME}"'),
            f"Translation appTitle ({os.path.basename(path)})",
        )


def patch_constants(text):
    text = re.sub(r'static const appName\s*=\s*"[^"]+";', f'static const appName = "{APP_NAME}";', text)
    text = re.sub(r"static const appName\s*=\s*'[^']+';", f"static const appName = '{APP_NAME}';", text)
    text = re.sub(r"https://" + r"t" + r"\.me/hiddify[^\"']*", CHANNEL_URL, text)
    text = re.sub(r"https://" + r"github" + r"\.com/hiddify/hiddify-app[^\"']*", BOT_URL, text)
    text = re.sub(r"https://" + r"hiddify" + r"\.com[^\"']*", WEB_URL, text)
    text = text.replace("Color(0xFF99AD7A)", "Color(0xFFA3FF12)")
    text = text.replace("Color(0xFF3282B8)", "Color(0xFF10B981)")
    return text


def patch_app_theme(text):
    text = text.replace("const Color(0xFF293CA0)", "const Color(0xFFA3FF12)")
    dark_scheme_old = (
        "darkColorScheme ?? ColorScheme.fromSeed(seedColor: const Color(0xFFA3FF12), brightness: Brightness.dark);"
    )
    dark_scheme_new = (
        "const ColorScheme.dark(\n"
        "      primary: Color(0xFFA3FF12),\n"
        "      onPrimary: Color(0xFF050608),\n"
        "      secondary: Color(0xFF10B981),\n"
        "      onSecondary: Color(0xFF050608),\n"
        "      tertiary: Color(0xFF2FD4FF),\n"
        "      surface: Color(0xFF0B0E14),\n"
        "      onSurface: Color(0xFFF3F6FC),\n"
        "      error: Color(0xFFFF4D6D),\n"
        "    );"
    )
    text = text.replace(dark_scheme_old, dark_scheme_new)
    black_tok = "Colors." + "black"
    text = text.replace(
        f"scaffoldBackgroundColor: mode.trueBlack ? {black_tok} : scheme.surface,",
        f"scaffoldBackgroundColor: mode.trueBlack ? {black_tok} : const Color(0xFF050608),",
    )
    return text


def patch_android_gradle(text):
    old_id = "app." + "hiddify." + "com"
    text = re.sub(r'applicationId\s*=?\s*["\']' + re.escape(old_id) + r'["\']', f'applicationId = "{APP_ID}"', text)
    text = text.replace(old_id, APP_ID)
    return text


def patch_android_manifest(text):
    text = re.sub(r'android:label="[^"]*"', f'android:label="{APP_NAME}"', text)
    if f'android:scheme="{URL_SCHEME}"' not in text and 'android:scheme="hiddify"' in text:
        text = text.replace(
            'android:scheme="hiddify"',
            f'android:scheme="hiddify" /><data android:scheme="{URL_SCHEME}"',
            1,
        )
    return text


def patch_windows_files():
    patch_file(
        "windows/runner/main.cpp",
        lambda t: t.replace('L"Hiddify"', f'L"{APP_NAME}"'),
        "Windows window title",
    )
    patch_file(
        "windows/runner/Runner.rc",
        lambda t: t.replace('"Hiddify', f'"{APP_NAME}'),
        "Windows Runner.rc metadata",
    )


def patch_logos():
    src_svg = "assets/thelastvpn/logo.svg"
    if not os.path.exists(src_svg):
        return
    for target in glob.glob("assets/images/*logo*.svg"):
        shutil.copyfile(src_svg, target)
        print(f"[OK]   Replaced SVG logo: {target}")


def disable_sentry():
    sentry_dom = "sentry." + "io"
    sentry_re = r"https://[a-zA-Z0-9@._-]+" + re.escape(sentry_dom) + r"/[0-9]+"
    for path in glob.glob("lib/**/*.dart", recursive=True):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                t = "".join(f)
            if sentry_dom in t:
                t2 = re.sub(sentry_re, "", t)
                if t2 != t:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(t2)
                    print(f"[OK]   Scrubbed Sentry DSN in {path}")
        except Exception:
            pass


def main():
    print("=== Applying The Last VPN Liquid Glass Rebrand ===")
    write_power_button()
    patch_file("lib/features/home/widget/connection_button.dart", patch_connection_button, "Liquid Glass PowerButton")
    patch_translations()
    patch_file("lib/core/model/constants.dart", patch_constants, "Constants")
    for theme_path in glob.glob("lib/**/app_theme.dart", recursive=True):
        patch_file(theme_path, patch_app_theme, "Liquid Glass AppTheme")
    for gpath in ["android/app/build.gradle", "android/app/build.gradle.kts"]:
        patch_file(gpath, patch_android_gradle, "Android applicationId")
    patch_file("android/app/src/main/AndroidManifest.xml", patch_android_manifest, "Android Manifest")
    patch_windows_files()
    patch_logos()
    disable_sentry()
    print("=== Rebrand complete! ===")


if __name__ == "__main__":
    main()
