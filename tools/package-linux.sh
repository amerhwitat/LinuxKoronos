#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${BUILD_DIR:-$ROOT/build}"
VERSION="${VERSION:-0.1.0}"
ARCH="$(uname -m)"
BIN="$BUILD_DIR/koronos-host"
DITHER_BIN="$BUILD_DIR/chm-dither"
[[ -x "$BIN" ]] || { echo "missing built runtime: $BIN" >&2; exit 1; }
[[ -x "$DITHER_BIN" ]] || { echo "missing built dither utility: $DITHER_BIN" >&2; exit 1; }
OUT="$ROOT/dist"
STAGE="$OUT/LinuxKoronos-$VERSION-linux-$ARCH"
rm -rf "$STAGE"
install -d "$STAGE/bin" "$STAGE/share/doc/LinuxKoronos" "$STAGE/share/fonts/chimera-ar-en" "$STAGE/share/applications" "$STAGE/share/icons/hicolor/scalable/apps" "$STAGE/share/voiceconnect" "$STAGE/share/chimera/network" "$STAGE/share/man/man1"
install -d "$STAGE/bin" "$STAGE/share/doc/LinuxKoronos" "$STAGE/share/fonts/chimera-ar-en" "$STAGE/share/applications" "$STAGE/share/icons/hicolor/scalable/apps" "$STAGE/share/voiceconnect" "$STAGE/share/koronos"
FONT_STAGE="$BUILD_DIR/fonts/ar-en"
bash "$ROOT/tools/build-arabic-font-pack.sh" "$FONT_STAGE"
(cd "$FONT_STAGE" && sha256sum -c SHA256SUMS)
cp -a "$FONT_STAGE/." "$STAGE/share/fonts/chimera-ar-en/"
install -m 0755 "$BIN" "$STAGE/bin/koronos-host"
install -m 0755 "$DITHER_BIN" "$STAGE/bin/chm-dither"
install -m 0755 "$ROOT/tools/chimera-node-mesh.py" "$STAGE/bin/chm-node-mesh"
install -m 0644 "$ROOT/data/network/peers.json" "$ROOT/data/network/models.json" "$ROOT/data/network/drivers.json" "$STAGE/share/chimera/network/"
install -m 0644 "$ROOT/docs/man/chm-dither.1" "$STAGE/share/man/man1/"
install -m 0755 "$ROOT/desktop/koronos_gui.py" "$STAGE/share/koronos/koronos_gui.py"
install -m 0644 "$ROOT/packaging/linuxkoronos.desktop" "$STAGE/share/applications/linuxkoronos.desktop"
install -m 0644 "$ROOT/packaging/voiceconnect-p2p.desktop" "$STAGE/share/applications/voiceconnect-p2p.desktop"
# Brand/avatar resources are staged even when the optional native client is not bundled.
install -m 0644 "$ROOT/voice/assets/voiceconnect-app-icon.svg" "$STAGE/share/icons/hicolor/scalable/apps/voiceconnect.svg"
install -m 0644 "$ROOT/voice/assets/voiceconnect-feature-icons.svg" "$STAGE/share/voiceconnect/feature-icons.svg"
install -m 0644 "$ROOT/voice/assets/voiceconnect-avatars.json" "$STAGE/share/voiceconnect/avatars.json"
# Call-control tiles sliced from the reference sheet; manifest.json carries the
# source hash, cell box and per-tile hash so the staged set stays verifiable.
install -d "$STAGE/share/voiceconnect/icons"
cp -a "$ROOT/voice/assets/icons/." "$STAGE/share/voiceconnect/icons/"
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
     ./bin/chm-dither --self-test
     ./bin/chm-node-mesh map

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
