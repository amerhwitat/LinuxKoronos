# LinuxKoronos cross-OS implementation gap audit — 2026-12-18

## Repository role

LinuxKoronos is a Linux-hosted Koronos runtime. Its `koronos-host` binary is an unprivileged Linux process. Linux supplies its scheduler, virtual memory, VFS, networking, interrupt handling, device drivers and FPU context management. This repository is not a freestanding kernel and does not boot bare metal.

The authoritative native kernel audit is maintained in ChimeraIIOS at `docs/engineering/CROSS_OS_W2K_LINUX_IMPLEMENTATION_GAP_AUDIT_2026-12-18.md`. OctavianOS vendors that source and integrates the ISO/userspace targets.

## What is actually implemented here

- C++20 CLI: `src/main.cpp`, including `uname(2)` host reporting, explicit host profile, `fork/execvp/waitpid` process adapter, and desktop profile launcher.
- CMake/CTest smoke tests and packaging.
- Optional Tk desktop console and Linux desktop/VoiceConnect integration assets.
- Network probe/bootstrap and installer NIC-first planning helpers that use Linux tools and packages.
- W2K-ASM source manifest/audit metadata only; the original 27,751,702-byte attachment is not checked into this repository. Manifest SHA-256: `58bc2023274e8c805e6c8bf55e5a8a30f255718bf64e0f50acbe7a0315abb64c`. No Windows-era assembly is copied or directly ported here.

## Gaps in this repository

| Area | Current status | Further implementation appropriate here |
|---|---|---|
| Host lifecycle | Basic one-shot child execution; no persistent process supervisor | Add explicit job/session lifecycle, signal forwarding, bounded shutdown, process-group cleanup and tests |
| Device discovery | NIC probe/bootstrap scripts and package list; relies on Linux sysfs/udev/lspci/ethtool and distro driver packages | Improve hardware inventory, package/firmware provenance, rollback and supported-driver reporting |
| Installer planning | NIC-first plan generation; not a native disk installer | Keep host-side plan read-only; any privileged operation needs explicit review and a separate transaction backend |
| Desktop | Tk console and launcher integration; shell/compositor are external | Improve host UX and packaging; do not claim a native Koronos compositor |
| W2K synchronization/dispatcher/FPU | Not implemented in this app; Linux kernel already owns these primitives | Use pthread/futex/signal/atomic/Linux APIs through documented interfaces; do not reimplement kernel locks in this process |
| Native drivers / PCI / USB / storage | Not provided by this host runtime | Use supported Linux kernel drivers; native Koronos driver work belongs in ChimeraIIOS |
| Native boot, Recovery, bare metal | Not provided | Do not add a second bootloader/kernel here; keep native target work in Chimera and distribution integration in Octavian |

## W2K-ASM and Linux source availability

The W2K-ASM inventory describes legacy critical sections, interlocked operations, events, spinlocks, interrupt dispatch, context switching, x87 emulation, exception state and architecture-specific dynamic thunks. The original source bytes are not in this repository, and the inventory is not a complete line-level source ledger. The material is a behavioral reference only pending provenance/licensing review.

Linux equivalents for the host runtime are already available from the host kernel:
- mutexes: `kernel/locking/mutex.c`
- futexes: `kernel/futex/core.c`
- scheduler/context switching: `kernel/sched/core.c`
- generic IRQ handling: `kernel/irq/handle.c`
- x86 FPU/XSTATE: `arch/x86/kernel/fpu/core.c`
- PCI driver model: `Documentation/PCI/pci.rst` / current kernel PCI driver docs
- USB xHCI, NVMe, AHCI, virtio and DRM drivers in `drivers/`

These are Linux kernel implementations, not APIs that an ordinary userspace process can invoke directly as driver code. Use POSIX/Linux user APIs or the existing sysfs/netlink/udev/package interfaces. For new privileged host functionality, require least privilege and explicit consent.

## Priority backlog

1. **P0 — Host process lifecycle:** process groups, signal forwarding, bounded shutdown, child reaping, no-shell argument handling, and failure-path tests.
2. **P1 — Driver inventory:** normalize PCI/USB/network/storage identity and bound-driver/firmware/package evidence from Linux sources; never infer that an unbound device is supported.
3. **P1 — Installer planner:** add disk topology, ESP and OS discovery to read-only plans; do not write partition tables or EFI variables from the host helper without a separately reviewed transaction and rollback design.
4. **P2 — Desktop integration:** improve app launch diagnostics, session health, accessibility and package verification while keeping the hosted/native distinction explicit.
5. **Native upstream:** synchronization, scheduler, FPU, IRQ, PCI/DMA, USB, block/VFS, installer/recovery and compositor work remains owned by ChimeraIIOS and synced into OctavianOS.

## Acceptance

- CMake warnings-as-errors build and CTest pass.
- Host process tests cover exit status, signal exit, interrupted wait, missing executable, argument boundaries, child cleanup and timeout.
- Inventory tests use fixture sysfs trees and clearly distinguish detected, bound, firmware-present and package-available states.
- Privileged operations are absent from ordinary host commands; any future operation must have explicit authorization and dry-run output.
- A passing LinuxKoronos test never counts as freestanding-kernel, ISO, BIOS/UEFI, native desktop or hardware-driver acceptance.
