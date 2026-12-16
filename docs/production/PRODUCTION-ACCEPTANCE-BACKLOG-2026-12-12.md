# LinuxKoronos — Hosted/Native Boundary and Production Acceptance
Date: 2026-12-12
Status: acceptance contract only. Hosted adapter success is not freestanding kernel certification.

## Runtime boundary
- Clearly label hosted Linux runtime, Debian packages/adapters, and freestanding Koronos kernel as separate products.
- Keep hosted compatibility useful without claiming it satisfies native boot, native PID 1, native VFS or native driver requirements.
- Pin host ABI, dependencies, package provenance and runtime capabilities.

## Native workstream
- Define a clean interface for boot handoff, HAL, VFS, process lifecycle, scheduler, device discovery and native session startup.
- Integrate native display, NIC, audio, storage and input drivers only with device-backed tests.
- Provide a software display fallback and explicit missing-driver reporting.

## Build and release
- Reproducibly build host packages and live ISO independently.
- Record exact source commit, package manifest, image digest and boot evidence.
- Separate VM smoke tests from physical hardware tests.
- Exit: every release claim maps to a tested runtime mode and an attached artifact/evidence bundle.

## VoiceConnect
- Integrate authenticated discovery and TURN configuration with secret-safe credential handling.
- Verify IPv4 defaults, IPv6 opt-in policy where required, network changes, relay-only fallback and two-device external-network tests.
- Never include TURN credentials or private keys in logs, artifacts or committed configuration.

## Installer/recovery
- Do not perform destructive disk operations without explicit user confirmation.
- Require transaction journal, rollback and recovery tests on disposable media before production claim.

## Definition of done
Reviewed PR, reproducible build, tests on declared host/native target, artifact SHA-256, logs and accurate support matrix.
