# Agile implementation backlog — LinuxKoronos

**Product boundary:** LinuxKoronos is currently a Linux-hosted Koronos adapter/runtime. It is not a freestanding Koronos kernel. Maintain that distinction in UI labels, package metadata and release reports.

## Sprint 0 — reproducible host package (P0)
- Clean CMake/Ninja build on supported Linux distributions.
- Package install/uninstall and service lifecycle tests.
- Command catalog must distinguish native Linux binaries, scripts, aliases and unavailable commands.
- Preserve exact build logs, package SHA-256 and dependency manifests.

## Sprint 1 — desktop shell (P0)
- Validate all six named desktop profiles and profile persistence.
- Scrollable workspaces/windows/panels; keyboard and pointer navigation.
- Single/double/triple-click contract; icon size modes and manifest validation.
- Drag/drop shortcuts only where the shell implements safe file/URI handling.
- UTF-8, Arabic shaping and BiDi tests with Amiri/Noto fonts where available.

**Exit:** automated browser-shell tests plus Linux GUI runtime smoke test. Do not label this a native Koronos compositor.

## Sprint 2 — authorized mobile maintenance (P0)
- Identify connected devices using supported USB/ADB/Fastboot interfaces; show exact model, codename, product, current build and bootloader state.
- Require an exact-device signed image/profile match and verify hashes/signatures before any write.
- Backup user data where the platform supports it; separately explain that app-private data and credentials may not be exportable.
- Require explicit OEM-authorized unlock state, user confirmation, power/battery checks and stable USB connection.
- Provide dry-run, staged flash, post-flash verification and recovery/rollback guidance.
- Never bypass OEM authorization, bootloader locks, Verified Boot, FRP or anti-rollback protections.

**Exit:** mocked-device tests first; then physical device tests with OEM-approved images. No hardware test means no flashing acceptance claim.

## Sprint 3 — VoiceConnect integration (P1)
- Package launcher and actual native client as optional components.
- Report whether signaling, STUN and TURN are configured; do not claim internet P2P from LAN discovery.
- Persist peers only with user consent and protect tokens/credentials.
- Cross-platform interoperability tests with VoiceConnect-P2P.

## Sprint 4 — system diagnostics and drivers (P1)
- Read-only hardware inventory and network diagnostics.
- Driver provenance, signed packages, compatibility checks and user-approved rollback.
- Process and resource telemetry from real Linux APIs; permission-gated process actions.
- Environment variables and host settings UI; avoid fake Windows registry emulation.

## Sprint 5 — ISO and release (P0)
- Build a reproducible LinuxKoronos live ISO.
- Boot in QEMU and physical test hardware; capture boot logs, screenshots and hashes.
- Keep host-runtime acceptance separate from Chimera native Koronos acceptance.

Every sprint PR must include build/test commands, exact outputs, package hashes, supported host matrix, known limitations and rollback plan.
