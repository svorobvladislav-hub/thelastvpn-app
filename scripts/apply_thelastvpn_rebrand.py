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
        old = f.read()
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
    text = re.sub(r"https://t\.me/hiddify[^\"']*", CHANNEL_URL, text)
    text = re.sub(r"https://github\.com/hiddify/hiddify-app[^\"']*", BOT_URL, text)
    text = re.sub(r"https://hiddify\.com[^\"']*", WEB_URL, text)
    text = text.replace("Color(0xFF99AD7A)", "Color(0xFFA3FF12)")
    text = text.replace("Color(0xFF3282B8)", "Color(0xFF10B981)")
    return text


def patch_app_theme(text):
    import_line = "import 'package:hiddify/features/thelastvpn/liquid_glass.dart';"
    if import_line not in text:
        text = import_line + "\n" + text
    if "TheLastThemeOverride.applyLiquidGlass" not in text:
        pattern = re.compile(r'(ThemeData\s+darkTheme\s*\([^)]*\)\s*\{[\s\S]*?return\s+)(ThemeData\()', re.MULTILINE)
        def _wrap(m):
            return m.group(1) + "TheLastThemeOverride.applyLiquidGlass(" + m.group(2)
        new_text, n = pattern.subn(_wrap, text, count=1)
        if n == 1:
            idx = new_text.find("TheLastThemeOverride.applyLiquidGlass(")
            depth = 0
            started = False
            insert_pos = -1
            for i in range(idx + len("TheLastThemeOverride.applyLiquidGlass("), len(new_text)):
                ch = new_text[i]
                if ch == '(':
                    depth += 1
                    started = True
                elif ch == ')':
                    depth -= 1
                    if started and depth == 0:
                        insert_pos = i + 1
                        break
            if insert_pos != -1:
                text = new_text[:insert_pos] + ")" + new_text[insert_pos:]
    return text


def patch_android_gradle(text):
    text = re.sub(r'applicationId\s*=?\s*["\']app\.hiddify\.com["\']', f'applicationId = "{APP_ID}"', text)
    text = text.replace("app.hiddify.com", APP_ID)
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
    for path in ["windows/runner/main.cpp", "windows/runner/Runner.rc", "windows/CMakeLists.txt"]:
        patch_file(
            path,
            lambda t: t.replace("Hiddify", APP_NAME).replace("hiddify.exe", "TheLastVPN.exe"),
            f"Windows branding ({path})",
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
                t = f.read()
            if "sentry.io" in t:
                t2 = re.sub(r"https://[a-zA-Z0-9@._-]+sentry\.io/[0-9]+", "", t)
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
