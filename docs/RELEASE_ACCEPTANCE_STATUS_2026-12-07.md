# Release acceptance status — 2026-12-07

This ledger distinguishes Linux-hosted Koronos packaging from a freestanding/native Koronos operating system.

## Source and build evidence

- Inspected source commit: `20b90ffe95df096ed72cbeb086aa26e4e2e3564d`.
- Linux builder run [47869487789](https://github.com/amerhwitat/LinuxKoronos/actions/runs/47869487789): completed successfully. Artifacts include `linuxkoronos-host-executable-X64` and `linuxkoronos-linux-hosted-X64`.
- Hosted-runtime ISO run [47850909619](https://github.com/amerhwitat/LinuxKoronos/actions/runs/47850909619): completed successfully and published a hosted-runtime ISO artifact.
- Font-pack work includes pinned source revision, licensing metadata and checksum verification. This does not by itself prove native shaping/bidi integration or taskbar language switching.
- Open PR #15 explicitly describes its six-profile desktop as a browser preview. It is not a native Koronos graphical session.

## Acceptance blockers — not accepted

- Freestanding native Koronos PID 1, production scheduler/context switching and VFS/storage.
- Production native boot and Live, Installer, Recovery and installed-OS desktop handoff.
- Native graphical-session screenshot.
- Full Arabic/English font binaries, shaping, bidi rendering and native taskbar language switching.
- Native NIC, display and audio drivers with physical-device testing and rollback.
- Complete Java, C/C++, Perl, Python and .NET compiler/runtime integration.
- System-manager KPI/process-tree controls, shared RNN/LLM node exchange and full application integration.
- Transactional dual-/multi-boot installation and rollback.
- Physical VoiceConnect peer-to-peer and TURN-only acceptance.

## Release gate

Label Linux-hosted packages and ISOs as host-backed. They are useful deliverables but do not establish a freestanding kernel, native driver stack, or native Koronos desktop. Preserve exact artifact checksums and require hardware and boot evidence before production claims.
