#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${BUILD_DIR:-$ROOT/build}"
VERSION="${VERSION:-0.1.0}"
ARCH="$(uname -m)"
BIN="$BUILD_DIR/koronos-host"
[[ -x "$BIN" ]] || { echo "missing built runtime: $BIN" >&2; exit 1; }
OUT="$ROOT/dist"
STAGE="$OUT/LinuxKoronos-$VERSION-linux-$ARCH"
rm -rf "$STAGE"
install -d "$STAGE/bin" "$STAGE/share/doc/LinuxKoronos" "$STAGE/share/fonts/chimera-ar-en" "$STAGE/share/applications"
FONT_STAGE="$BUILD_DIR/fonts/ar-en"
bash "$ROOT/tools/build-arabic-font-pack.sh" "$FONT_STAGE"
(cd "$FONT_STAGE" && sha256sum -c SHA256SUMS)
cp -a "$FONT_STAGE/." "$STAGE/share/fonts/chimera-ar-en/"
install -m 0755 "$BIN" "$STAGE/bin/koronos-host"
install -m 0644 "$ROOT/packaging/voiceconnect-p2p.desktop" "$STAGE/share/applications/voiceconnect-p2p.desktop"
install -m 0644 "$ROOT/README.md" "$STAGE/share/doc/LinuxKoronos/README.md"
install -m 0644 "$ROOT/LICENSE" "$STAGE/share/doc/LinuxKoronos/LICENSE"
if [[ -f "$ROOT/packaging/voiceconnect/voiceconnect-p2p" ]]; then
  install -m 0755 "$ROOT/packaging/voiceconnect/voiceconnect-p2p" "$STAGE/bin/voiceconnect-p2p"
  install -m 0644 "$ROOT/packaging/voiceconnect/voiceconnect-p2p.desktop" "$STAGE/share/applications/voiceconnect-p2p.desktop"
  install -m 0644 "$ROOT/packaging/voiceconnect/README.md" "$STAGE/share/doc/LinuxKoronos/VOICECONNECT.md"
fi
cat > "$STAGE/README-INSTALL.txt" <<'EOF'
LinuxKoronos hosted runtime
---------------------------
Run: ./bin/koronos-host info
     ./bin/koronos-host profile
     ./bin/koronos-host run -- PROGRAM [ARG ...]

This is an unprivileged Linux-hosted process adapter. Linux remains the kernel.
It does not boot bare-metal Koronos or install/flash a mobile operating system.

Optional Arabic/English fonts are bundled under share/fonts/chimera-ar-en.
They are SIL Open Font License 1.1 fonts; verify SHA256SUMS before use.
For a per-user Linux install, copy the TTF/OTF files to ~/.local/share/fonts
and run: fc-cache -f ~/.local/share/fonts
EOF
tar -C "$OUT" -czf "$STAGE.tar.gz" "$(basename "$STAGE")"
sha256sum "$STAGE.tar.gz" > "$STAGE.tar.gz.sha256"
printf 'Package: %s\nChecksum: %s\n' "$STAGE.tar.gz" "$STAGE.tar.gz.sha256"
