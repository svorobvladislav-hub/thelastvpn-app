#!/usr/bin/env python3
"""
The Last VPN — Automated Rebrand & Liquid Glass Theme Patcher for hiddify-app.
Safe, idempotent, runs automatically in GitHub Actions before flutter build.
"""
import os
import re
import glob
import shutil

APP_NAME = "The Last VPN"
APP_ID = "vpn.thelast.app"
URL_SCHEME = "thelastvpn"
BOT_URL = "https://t.me/TheLastVpn_bot"
CHANNEL_URL = "https://t.me/THE_LAST_VPN_OFFICIAL"
SUPPORT_URL = "https://t.me/Vladislav_Svorob_WindPartners"
WEB_URL = "https://thelastvpn.svorob-4vladislav.workers.dev"


def patch_file(path, fn, label):
    if not os.path.exists(path):
        print(f"[SKIP] {label}: {path} not found")
        return False
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        old = [invalid URL]()
    new = fn(old)
    if new != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"[OK]   {label}: {path}")
        return True
    print(f"[SAME] {label}: {path}")
    return False


def patch_constants(text):
    text = re.sub(r'static const appName\s*=\s*"[^"]+";', f'static const appName = "{APP_NAME}";', text)
    text = re.sub(r"static const appName\s*=\s*'[^']+';", f"static const appName = '{APP_NAME}';", text)
    text = re.sub(r"[invalid URL]"']*", CHANNEL_URL, text)
    text = re.sub(r"[invalid URL]"']*", BOT_URL, text)
    text = re.sub(r"[invalid URL]"']*", WEB_URL, text)
    text = text.replace("Color(0xFF99AD7A)", "Color(0xFFA3FF12)")
    text = text.replace("Color(0xFF3282B8)", "Color(0xFF10B981)")
    return text


def patch_app_theme(text):
    # Patch native material_ui ColorScheme & scaffold directly (no flutter/material.dart conflict)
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
    text = text.replace(
        "scaffoldBackgroundColor: mode.trueBlack ? [invalid URL] : scheme.surface,",
        "scaffoldBackgroundColor: mode.trueBlack ? [invalid URL] : const Color(0xFF050608),",
    )
    return text


def patch_android_gradle(text):
    text = re.sub(r'applicationId\s*=?\s*["\']app\.hiddify\.com["\']', f'applicationId = "{APP_ID}"', text)
    text = text.replace("app.hidd[invalid URL]", APP_ID)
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
    for path in glob.glob("lib/**/*.dart", recursive=True):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                t = [invalid URL]()
            if "[invalid URL]" in t:
                t2 = re.sub(r"[invalid URL]", "", t)
                if t2 != t:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(t2)
                    print(f"[OK]   Scrubbed Sentry DSN in {path}")
        except Exception:
            pass


def main():
    print("=== Applying The Last VPN Liquid Glass Rebrand ===")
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
