# Release acceptance status — 2026-12-07

This ledger distinguishes Linux-hosted Koronos packaging from a freestanding/native Koronos operating system.

## Source and build evidence

- Inspected source commit: `20b90ffe95df096ed72cbeb086aa26e4e2e3564d`.
- Earlier Linux builder run [47869487789](https://github.com/amerhwitat/LinuxKoronos/actions/runs/47869487789) passed; the hosted package SHA-256 was `f6bec7677412f376e81bf62bc76f7ad3c1904dbc3394b9e470382bd292782a6e`, independently matched against its included checksum.
- Latest PR validation run [47880608020](https://github.com/amerhwitat/LinuxKoronos/actions/runs/47880608020) completed successfully. Hosted-runtime artifact [16087606654](https://github.com/amerhwitat/LinuxKoronos/actions/runs/47880608020/artifacts/16087606654) uploaded with Actions ZIP SHA-256 `770bcca50dbb5ed8ef60a287492a9ba53306a9295028766ae563b153411f2758`; host executable artifact [16087127305](https://github.com/amerhwitat/LinuxKoronos/actions/runs/47880608020/artifacts/16087127305) uploaded with ZIP SHA-256 `e4365d4d735d6f58c2892ccaf35d7d7e8040f572f6f73cde633a74c298612746`.
- Latest hosted build passed two CTest cases, host smoke tests and three VoiceConnect desktop packaging contract tests. The output is explicitly a Linux-hosted runtime and host executable, not a freestanding Koronos OS.
- Font-pack step pinned Google Fonts source revision `4662aa00aa3cbe69de11428b65ead922c2ab9683` and verified Amiri, Noto Naskh Arabic, Noto Sans Arabic/Latin and Scheherazade New font checksums.
- Hosted-runtime ISO run [47850909619](https://github.com/amerhwitat/LinuxKoronos/actions/runs/47850909619) produced a host-backed ISO, not a freestanding Koronos ISO. Open PR #15's six-profile desktop is a browser preview, not a native graphical session.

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
