# Native Koronos integration status

Last reviewed: 2026-12-09

## Source of truth

The freestanding kernel and native userspace bootstrap are maintained in
[amerhwitat/ChimeraIIOS](https://github.com/amerhwitat/ChimeraIIOS), not in this
Linux-hosted adapter repository. The initramfs/bootstrap work formerly tracked
by [ChimeraIIOS PR #320](https://github.com/amerhwitat/ChimeraIIOS/pull/320)
was merged on 2026-11-25 as
[`3a46e53a909b0bda077a60a345d6ce838dbb2671`](https://github.com/amerhwitat/ChimeraIIOS/commit/3a46e53a909b0bda077a60a345d6ce838dbb2671).

That merged work includes a bounded freestanding newc/CRC-newc parser, an
in-memory read-only initramfs namespace, bounded RAM `/tmp`, target CPIO
module validation, and a narrow bootstrap file syscall ABI for selected
operations. It is an early bootstrap foundation, not a general-purpose VFS.

## Remaining native acceptance work

The following must remain separate implementation and test gates:

- architecture context save/restore, independent process stacks, timer
  preemption and a real process scheduler;
- AP startup, per-CPU scheduling and measured SMP execution;
- block-device drivers, partition discovery, persistent filesystem and
  general VFS/mount semantics;
- process-owned descriptor tables, `execve`, supervised persistent PID 1,
  child lifecycle and installed-root handoff;
- installer disk transactions/rollback and recovery filesystem repair;
- native graphics/input drivers, compositor, GPU acceleration and desktop
  session lifecycle;
- genuine native command implementations and provider conformance;
- independently captured BIOS/UEFI target boot traces and release acceptance.

A successful hosted build, parser unit test, ISO packaging job, or kernel boot
smoke test does not satisfy these runtime gates. Do not mark the native edition
production-ready until each gate has implementation evidence and target-level
acceptance evidence.

## LinuxKoronos boundary

This repository's `koronos-host` executable remains a Linux-hosted utility.
Linux supplies its kernel, scheduler, virtual memory, VFS, networking and
device drivers. The hosted executable is useful for developer workflows but
is not the freestanding Koronos kernel, a native desktop, or a flashable phone
image. Keep native-kernel source changes in ChimeraIIOS and use this document
to track the cross-repository acceptance boundary.
