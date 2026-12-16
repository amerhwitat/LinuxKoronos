# Cross-OS implementation roadmap and PDCA gates — 2026-12-15

## Platform role

LinuxKoronos is the Linux-hosted Koronos runtime/builder. It is not a freestanding kernel or a separate bare-metal OS image unless a separately engineered and tested target is explicitly added. Reuse shared ChimeraIIOS contracts where appropriate, but retain Linux host-kernel, userspace and packaging boundaries.

## Phase 1 — Host boot, display, recovery targets

- Verify Linux builder/runtime startup, target selection, host display and recovery/diagnostic shell behavior.
- Use SVGA/framebuffer preferences only for VM/boot media paths that expose them; do not imply that a host desktop session controls firmware video modes.
- Init.mp4 and sequential frame fallback belong to the appropriate graphical/boot UI layer.
- Maintain verified wallpaper manifests and per-profile defaults.
- Gate: Linux-hosted runtime starts its actual GUI/session and diagnostic shell; a browser preview is not native Linux app evidence.

## Phase 2 — Desktop and interaction

- Implement/test viewport scrolling, click/double/triple-click, drag/drop, icon scaling, keyboard shortcuts, context menus and display settings in the Linux desktop toolkit.
- Provide data-driven desktop profiles, taskbar variants, opacity, gadgets, terminal/shell choices, browser launchers and VoiceConnect integration where dependencies are installed.
- Gate: desktop process starts on a supported Linux display backend and passes input/resize/launcher tests.

## Phase 3 — Linux integration, W2K-ASM, drivers and toolchains

- Treat Linux kernel drivers and userspace as host facilities first. Detect PCI/USB/display/audio/network hardware using supported Linux interfaces; do not reimplement or replace host drivers from an application.
- Audit the available W2K-ASM text extraction by source, architecture and provenance. The named Notepad.txt.pdf is not confirmed available in this repository audit. Port verified portable algorithms or compatibility-layer routines only, with license and ABI checks.
- Reference pinned Linux kernel/userspace source revisions, including the user-specified https://elixir.bootlin.com/linux/v7.2.2/source, while respecting upstream licensing and host ABI compatibility.
- Integrate C/C++/Java/Perl/Python/.NET toolchains as optional packages; ensure commands invoke real installed providers.
- Validate UTF-8, Arabic shaping, BiDi and RTL across terminal, desktop and applications.
- System Manager must use actual Linux process, resource and environment APIs; registry/configuration UI must clearly distinguish Linux configuration from Windows registry emulation.
- Gate: package tests, Linux distro/version matrix, hardware detection and process-control permissions.

## Phase 4 — Node mesh, model exchange and mobile flashing

- Build opt-in authenticated peer connectivity with explicit consent, identity/trust display, disconnect controls, versioned JSON model/driver metadata, hashes and provenance.
- Mobile flash tool is a host application. Detect exact device/product/variant and use vendor-authorized interfaces only. Verify signed firmware, hashes, compatibility, backups and explicit write confirmation.
- Do not bypass OEM authorization, bootloader locks, Verified Boot or FRP.
- Gate: mocked-device tests and authorized-device tests, including interruption/recovery.

## Phase 5 — PDCA builds and runtime acceptance

Plan -> Do -> Check -> Act for each isolated change. Record Linux distribution, kernel version, dependencies, commit SHA, workflow run, package/ISO checksum and test logs.

Required evidence:
- Linux builder and runtime start on supported hosts.
- Desktop/session, input, networking, audio and storage integration tests.
- Recovery/diagnostic workflow and package rollback.
- If producing a live ISO, prove boot and target behavior in QEMU/VM on the supported Linux-hosted path; do not call it a freestanding Koronos kernel ISO.
- Mobile tool package tests and device authorization checks.

Compilation and browser previews do not prove host runtime acceptance or hardware compatibility.

## Current audit snapshot

- Main head at audit: 90f0cd2fb85a9c4e7083591bbba50c28fee4160b.
- Open PRs include #35 (Linux-hosted NIC bootstrap), #37 (desktop GUI/package artifacts), #38 (model-training audit), and #36 (shared contract sync).
- The Linux builder/hosted-runtime CI run [49486029731](https://github.com/amerhwitat/LinuxKoronos/actions/runs/49486029731) completed successfully on 2026-12-15; see the CI evidence section below. This is hosted-runtime packaging evidence, not a freestanding ISO or hardware acceptance.
- Keep LinuxKoronos host-runtime evidence separate from ChimeraIIOS/OctavianOS native-kernel evidence.

## Change control

Keep changes in isolated PRs. Do not claim unsupported hardware, successful device flashing, a freestanding kernel, production-ready ISO status or screenshots without evidence.

## CI evidence update — 2026-12-15

- Linux builder workflow run [49486029731](https://github.com/amerhwitat/LinuxKoronos/actions/runs/49486029731) completed successfully. Configure, build, tests, hosted-runtime/process-adapter smoke test, optional VoiceConnect desktop packaging contract, runtime package creation and artifact uploads all passed.
- This verifies the hosted Linux runtime/build package path in CI. It does not prove a freestanding Koronos kernel, a bootable LinuxKoronos ISO, or hardware/device compatibility. Keep these claims separate in release notes and dashboards.
