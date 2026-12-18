#!/usr/bin/env bash
# Build the owner-authorized Koronos Mobile Maintenance desktop GUI.
# Packaging does not create firmware, upload images, unlock devices, or flash.
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP="$ROOT/flash_gui.py"
TRUST="$ROOT/trust/approved-keys.json"
OUT="$ROOT/dist"
WORK="$ROOT/build"
CHECK_ONLY=0

usage() {
  cat <<'EOF'
Usage: build-gui.sh [--check-only] [--dist-dir DIR] [--work-dir DIR]

  --check-only   Validate Python syntax, Tk support and trust-store presence.
  --dist-dir     Select output directory (default: mobile-maintenance/dist).
  --work-dir     Select PyInstaller work/spec directory (default: mobile-maintenance/build).

The resulting GUI still requires platform-tools, pinned OEM public keys,
signed firmware manifests and an already-authorized unlocked device.
This script does not generate or flash a mobile firmware image.
EOF
}

while (($#)); do
  case "$1" in
    --check-only) CHECK_ONLY=1; shift ;;
    --dist-dir) [[ $# -ge 2 ]] || { usage >&2; exit 2; }; OUT="$2"; shift 2 ;;
    --work-dir) [[ $# -ge 2 ]] || { usage >&2; exit 2; }; WORK="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

command -v python3 >/dev/null 2>&1 || { echo "python3 is required" >&2; exit 2; }
[[ -f "$APP" ]] || { echo "Missing GUI source: $APP" >&2; exit 2; }
[[ -f "$TRUST" ]] || { echo "Missing pinned OEM trust store: $TRUST" >&2; exit 2; }

python3 -m py_compile "$APP"
python3 - <<'PY'
import tkinter
print("Tkinter import: OK")
PY

if ((CHECK_ONLY)); then
  echo "GUI source checks passed; no package was produced."
  exit 0
fi

python3 -m PyInstaller --version >/dev/null 2>&1 || {
  echo "PyInstaller is required: python3 -m pip install pyinstaller" >&2
  exit 2
}

mkdir -p "$OUT" "$WORK"
case "${OSTYPE:-}" in
  msys*|cygwin*|win*)
    command -v cygpath >/dev/null || { echo "cygpath is required on Windows Git Bash" >&2; exit 2; }
    ROOT_NATIVE="$(cygpath -w "$ROOT")"
    DATA_ARG="$ROOT_NATIVE\\trust\\approved-keys.json;trust"
    SCRIPT_ARG="$ROOT_NATIVE\\flash_gui.py"
    ;;
  *)
    DATA_ARG="$TRUST:trust"
    SCRIPT_ARG="$APP"
    ;;
esac

python3 -m PyInstaller --noconfirm --clean --windowed --onedir \
  --name KoronosMobileMaintenance \
  --distpath "$OUT" --workpath "$WORK" --specpath "$WORK" \
  --add-data "$DATA_ARG" "$SCRIPT_ARG"

echo "Built GUI in $OUT/KoronosMobileMaintenance"
echo "This is a GUI package only; no firmware image was generated or flashed."
