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
install -d "$STAGE/bin" "$STAGE/share/doc/LinuxKoronos" "$STAGE/share/chimera/p2p/python" "$STAGE/share/chimera/p2p/schema" "$STAGE/share/chimera/docs" "$STAGE/share/chimera/data/network" "$STAGE/share/chimera/data/neural" "$STAGE/share/chimera/packaging/systemd" "$STAGE/share/chimera/rootfs/etc/profile.d"
install -m 0755 "$BIN" "$STAGE/bin/koronos-host"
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
mutual TLS and an explicit peer allowlist before starting it.
EOF
tar -C "$OUT" -czf "$STAGE.tar.gz" "$(basename "$STAGE")"
sha256sum "$STAGE.tar.gz" > "$STAGE.tar.gz.sha256"
printf 'Package: %s\nChecksum: %s\n' "$STAGE.tar.gz" "$STAGE.tar.gz.sha256"
