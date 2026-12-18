#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP="$ROOT/tools/mobile-maintenance-gui.py"
OUT="$ROOT/dist/mobile-maintenance"
python3 -m py_compile "$APP"
python3 -m pip install --user --upgrade pyinstaller
python3 -m PyInstaller --noconfirm --clean --windowed --name KoronosMobileMaintenance --distpath "$OUT" --workpath "$ROOT/build/mobile-maintenance" "$APP"
printf 'Built GUI: %s/KoronosMobileMaintenance\n' "$OUT"
printf 'Runtime dependency: Android SDK platform-tools (adb/fastboot); OpenSSL for OEM signature verification.\n'
