# LinuxKoronos execution tracker — 2026-12-17

## Delivery objective

Turn the current Linux-hosted Koronos runtime and GUI console into a reproducible, testable native OS delivery path. Do not conflate a hosted runtime with a standalone native kernel/desktop.

## Workstreams

1. Establish clean build instructions, supported host/toolchain matrix and reproducible artifacts.
2. Define the boundary between Linux-hosted services and native Koronos kernel/userspace components.
3. Integrate common command, application and configuration interfaces with ChimeraIIOS and OctavianOS without copying incompatible binaries or assuming ABI parity.
4. Complete VoiceConnect P2P integration with authenticated peer discovery, explicit connect/disconnect, encrypted transport, and user-controlled JSON model-data exchange.
5. Build System Manager telemetry, process controls and settings interfaces with least privilege and auditable actions.
6. Add Arabic UTF-8 shaping and BiDi/RTL tests at the UI boundary.
7. Validate native/hosted driver and device capability reporting; retain safe generic fallback.
8. Build and test a standalone release only when the native boot chain and userspace are independently demonstrated.

## W2K-ASM source gate

The referenced library path is `Library /code/W2K-ASM.txt`. The source corpus and `Notepad.txt.pdf` are not present in the accessible conversation files. Import and porting work must wait until the exact source artifact is available and provenance/licensing are reviewed. Historical proprietary source must not be copied into the project.

## Acceptance

- clean checkout build;
- unit/integration tests for runtime and desktop;
- network and P2P security tests;
- RTL/BiDi rendering tests;
- native boot evidence if claiming a standalone OS;
- signed/hash-verified release artifacts and documented limitations.

## Security boundary

Mobile workflows may perform authorized identification, backup, restore and OEM-supported flashing only. They must not bypass bootloader locks, Verified Boot, FRP or anti-theft controls.
