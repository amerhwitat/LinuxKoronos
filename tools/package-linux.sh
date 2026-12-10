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
install -d "$STAGE/bin" "$STAGE/share/doc/LinuxKoronos" "$STAGE/share/chimera/p2p/python" "$STAGE/share/chimera/p2p/schema" "$STAGE/share/chimera/docs" "$STAGE/share/chimera/data/network" "$STAGE/share/chimera/data/neural" "$STAGE/share/chimera/packaging/systemd" "$STAGE/share/chimera/signaling" "$STAGE/share/chimera/rootfs/etc/profile.d" "$STAGE/share/fonts/chimera-ar-en" "$STAGE/share/applications"
install -d "$STAGE/share/chimera/rootfs/usr/bin" "$STAGE/share/chimera/rootfs/usr/local/bin" "$STAGE/share/chimera/rootfs/usr/share/chimera/fonts" "$STAGE/share/chimera/rootfs/usr/share/chimera/i18n" "$STAGE/share/chimera/rootfs/usr/share/chimera/locales" "$STAGE/share/chimera/desktop-preview"
FONT_STAGE="$BUILD_DIR/fonts/ar-en"
bash "$ROOT/tools/build-arabic-font-pack.sh" "$FONT_STAGE"
(cd "$FONT_STAGE" && sha256sum -c SHA256SUMS)
cp -a "$FONT_STAGE/." "$STAGE/share/fonts/chimera-ar-en/"
install -m 0644 "$ROOT/rootfs/etc/profile.d/chimera-utf8-profile.sh" "$STAGE/share/chimera/rootfs/etc/profile.d/chimera-utf8-profile.sh"
install -m 0644 "$ROOT/rootfs/etc/profile.d/chimera-arabic-commands.sh" "$STAGE/share/chimera/rootfs/etc/profile.d/chimera-arabic-commands.sh"
install -m 0644 "$ROOT/config/fonts/free-fonts.json" "$STAGE/share/chimera/rootfs/usr/share/chimera/fonts/free-fonts.json"
install -m 0755 "$ROOT/tools/network/chimera-netctl.sh" "$STAGE/share/chimera/rootfs/usr/local/bin/chimera-netctl"
install -m 0755 "$ROOT/tools/storage/chimera-live-mounts.sh" "$STAGE/share/chimera/rootfs/usr/local/bin/chimera-live-mounts"
install -m 0755 "$ROOT/tools/storage/chimera-live-mounts-watch.sh" "$STAGE/share/chimera/rootfs/usr/local/bin/chimera-live-mounts-watch"
install -D -m 0644 "$ROOT/packaging/systemd/chimera-live-mounts.service" "$STAGE/share/chimera/rootfs/usr/lib/systemd/system/chimera-live-mounts.service"
install -D -m 0644 "$ROOT/packaging/systemd/chimera-live-mounts-watch.service" "$STAGE/share/chimera/rootfs/usr/lib/systemd/system/chimera-live-mounts-watch.service"
mkdir -p "$STAGE/share/chimera/rootfs/etc/systemd/system/multi-user.target.wants"
ln -sfn /usr/lib/systemd/system/chimera-live-mounts.service "$STAGE/share/chimera/rootfs/etc/systemd/system/multi-user.target.wants/chimera-live-mounts.service"
ln -sfn /usr/lib/systemd/system/chimera-live-mounts-watch.service "$STAGE/share/chimera/rootfs/etc/systemd/system/multi-user.target.wants/chimera-live-mounts-watch.service"
ln -sfn /usr/lib/systemd/system/chimera-signaling.service "$STAGE/share/chimera/rootfs/etc/systemd/system/multi-user.target.wants/chimera-signaling.service"
install -D -m 0644 "$ROOT/tools/network/chimera-udhcpc-script.sh" "$STAGE/share/chimera/rootfs/usr/local/lib/chimera/chimera-udhcpc-script.sh"
install -D -m 0644 "$ROOT/tools/network/signaling-server.mjs" "$STAGE/share/chimera/rootfs/usr/lib/chimera/signaling/signaling-server.mjs"
install -D -m 0644 "$ROOT/tools/network/package.json" "$STAGE/share/chimera/rootfs/usr/lib/chimera/signaling/package.json"
install -D -m 0644 "$ROOT/services/network/chimera-signaling.service" "$STAGE/share/chimera/rootfs/usr/lib/systemd/system/chimera-signaling.service"
install -D -m 0644 "$ROOT/services/network/signaling.env.example" "$STAGE/share/chimera/rootfs/usr/share/doc/linuxkoronos/signaling.env.example"
install -m 0644 "$ROOT/config/fonts/font-catalog.json" "$STAGE/share/chimera/rootfs/usr/share/chimera/fonts/font-catalog.json"
install -m 0644 "$ROOT/config/locales/en.json" "$STAGE/share/chimera/rootfs/usr/share/chimera/locales/en.json"
install -m 0644 "$ROOT/config/locales/ar.json" "$STAGE/share/chimera/rootfs/usr/share/chimera/locales/ar.json"
install -D -m 0644 "$ROOT/desktop/applications/chimera-network-manager.desktop" "$STAGE/share/chimera/rootfs/usr/share/applications/chimera-network-manager.desktop"
cp -a "$ROOT/desktop/web-shell/." "$STAGE/share/chimera/desktop-preview/"
install -m 0644 "$ROOT/packaging/voiceconnect-p2p.desktop" "$STAGE/share/applications/voiceconnect-p2p.desktop"

install -m 0644 "$ROOT/config/i18n/arabic-command-aliases.json" "$STAGE/share/chimera/rootfs/usr/share/chimera/i18n/arabic-command-aliases.json"
install -m 0644 "$ROOT/system/commands/chimera-arabic.json" "$STAGE/share/chimera/rootfs/usr/share/chimera/i18n/chimera-arabic.json"
python3 "$ROOT/tools/i18n/build_arabic_commands.py" --destdir "$STAGE/share/chimera/rootfs"
test -x "$STAGE/share/chimera/rootfs/usr/bin/عرض" && test -x "$STAGE/share/chimera/rootfs/usr/bin/حذف"
bash -n "$STAGE/share/chimera/rootfs/etc/profile.d/chimera-utf8-profile.sh" "$STAGE/share/chimera/rootfs/etc/profile.d/chimera-arabic-commands.sh"
dash -n "$STAGE/share/chimera/rootfs/etc/profile.d/chimera-utf8-profile.sh" "$STAGE/share/chimera/rootfs/etc/profile.d/chimera-arabic-commands.sh"
python3 -m json.tool "$STAGE/share/chimera/rootfs/usr/share/chimera/fonts/free-fonts.json" >/dev/null
python3 -m json.tool "$STAGE/share/chimera/rootfs/usr/share/chimera/fonts/font-catalog.json" >/dev/null
python3 -m json.tool "$STAGE/share/chimera/rootfs/usr/share/chimera/locales/en.json" >/dev/null
python3 -m json.tool "$STAGE/share/chimera/rootfs/usr/share/chimera/locales/ar.json" >/dev/null
python3 -m json.tool "$STAGE/share/chimera/rootfs/usr/share/chimera/i18n/arabic-command-aliases.json" >/dev/null
install -m 0755 "$BIN" "$STAGE/bin/koronos-host"
install -m 0644 "$ROOT/packaging/voiceconnect-p2p.desktop" "$STAGE/share/applications/voiceconnect-p2p.desktop"
install -m 0644 "$ROOT/README.md" "$STAGE/share/doc/LinuxKoronos/README.md"
install -m 0644 "$ROOT/LICENSE" "$STAGE/share/doc/LinuxKoronos/LICENSE"
install -m 0644 "$ROOT/p2p/python/node_fabric_service.py" "$STAGE/share/chimera/p2p/python/node_fabric_service.py"
install -m 0644 "$ROOT/p2p/python/__init__.py" "$STAGE/share/chimera/p2p/python/__init__.py"
install -m 0644 "$ROOT/p2p/schema/chimera-node-fabric-state.schema.json" "$STAGE/share/chimera/p2p/schema/chimera-node-fabric-state.schema.json"
install -m 0644 "$ROOT/p2p/schema/chimera-knowledge-record.schema.json" "$STAGE/share/chimera/p2p/schema/chimera-knowledge-record.schema.json"
install -m 0644 "$ROOT/data/network/node_fabric_state.json" "$STAGE/share/chimera/data/network/node_fabric_state.json"
install -m 0644 "$ROOT/data/neural/federated_knowledge.json" "$STAGE/share/chimera/data/neural/federated_knowledge.json"
install -m 0644 "$ROOT/docs/CHIMERA_NODE_FABRIC_OPERATIONS.md" "$STAGE/share/chimera/docs/CHIMERA_NODE_FABRIC_OPERATIONS.md"
install -m 0644 "$ROOT/docs/NODE_FABRIC_HOST_ADAPTER.md" "$STAGE/share/chimera/docs/NODE_FABRIC_HOST_ADAPTER.md"
install -m 0644 "$ROOT/packaging/systemd/chimera-node-fabric.service" "$STAGE/share/chimera/packaging/systemd/chimera-node-fabric.service"
install -m 0644 "$ROOT/packaging/systemd/chimera-live-mounts.service" "$STAGE/share/chimera/packaging/systemd/chimera-live-mounts.service"
install -m 0644 "$ROOT/packaging/systemd/chimera-live-mounts-watch.service" "$STAGE/share/chimera/packaging/systemd/chimera-live-mounts-watch.service"
install -m 0644 "$ROOT/tools/network/signaling-server.mjs" "$STAGE/share/chimera/signaling/signaling-server.mjs"
install -m 0644 "$ROOT/tools/network/package.json" "$STAGE/share/chimera/signaling/package.json"
install -m 0644 "$ROOT/tools/network/chimera-udhcpc-script.sh" "$STAGE/share/chimera/signaling/chimera-udhcpc-script.sh"
install -m 0644 "$ROOT/services/network/chimera-signaling.service" "$STAGE/share/chimera/packaging/systemd/chimera-signaling.service"
install -m 0644 "$ROOT/services/network/signaling.env.example" "$STAGE/share/chimera/signaling/signaling.env.example"
install -m 0644 "$ROOT/packaging/systemd/node-fabric.env.example" "$STAGE/share/chimera/packaging/systemd/node-fabric.env.example"
install -m 0644 "$ROOT/rootfs/etc/profile.d/chimera-environment-profile.sh" "$STAGE/share/chimera/rootfs/etc/profile.d/chimera-environment-profile.sh"
cat > "$STAGE/README-INSTALL.txt" <<'EOF'
LinuxKoronos hosted runtime
---------------------------
Run: ./bin/koronos-host info
     ./bin/koronos-host profile
     ./bin/koronos-host run -- PROGRAM [ARG ...]

This is an unprivileged Linux-hosted process adapter. Linux remains the kernel.
It does not boot bare-metal Koronos or install/flash a mobile operating system.
The optional Chimera trusted-node service is staged under share/chimera; configure
mutual TLS and an explicit peer allowlist before starting it. The desktop preview
and its WebRTC VoiceConnect P2P client are staged under
share/chimera/desktop-preview; serve them only from a trusted HTTPS/localhost origin.
The optional signaling relay source and service unit are under share/chimera/signaling
and share/chimera/packaging/systemd; install Node.js and the Debian node-ws package
(or run npm install in the signaling directory), then configure a strong
CHIMERA_SIGNAL_TOKEN, then enable the unit. Keep it on loopback and expose remote signaling only through a TLS/WSS reverse proxy.

Optional Arabic/English fonts are bundled under share/fonts/chimera-ar-en
and under share/chimera/rootfs/usr/share/chimera/fonts. They are SIL Open Font
License 1.1 fonts; verify SHA256SUMS before use. For a per-user Linux install,
copy the TTF/OTF files to ~/.local/share/fonts and run:
fc-cache -f ~/.local/share/fonts
EOF
tar -C "$OUT" -czf "$STAGE.tar.gz" "$(basename "$STAGE")"
sha256sum "$STAGE.tar.gz" > "$STAGE.tar.gz.sha256"
printf 'Package: %s\nChecksum: %s\n' "$STAGE.tar.gz" "$STAGE.tar.gz.sha256"
