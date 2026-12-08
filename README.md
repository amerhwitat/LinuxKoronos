# LinuxKoronos — Linux-hosted Koronos edition

LinuxKoronos is a hosted Koronos runtime for Linux builders and Linux workstations. It runs as an ordinary, unprivileged Linux process. **Linux remains the operating-system kernel** and continues to provide scheduling, virtual memory, filesystems, networking, and hardware drivers. This edition is not the freestanding Koronos microkernel and does not claim bare-metal boot capability.

## Implemented runtime (0.1.0)

- **Host discovery:** reports the Linux kernel release and host machine architecture using `uname(2)`.
- **Host profile:** explicitly identifies host-managed services and states that bare-metal kernel execution is not active.
- **Process adapter:** starts a named executable with an explicit argument vector using `fork(2)` and `execvp(3)`; it does not invoke a shell.
- **Exit propagation:** waits for the child, retries interrupted waits, and propagates exit status or signal-derived status.
- **Unprivileged by default:** no sudo, raw-device writes, filesystem mounts, bootloader changes, or implicit device permissions.

## Build and test

Requirements: Linux, CMake 3.20+, a C++20 compiler, GNU Make, and Bash.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --parallel
ctest --test-dir build --output-on-failure
bash tests/smoke.sh ./build/koronos-host
BUILD_DIR=build bash tools/package-linux.sh
```

The Linux builder workflow uses Ubuntu 24.04, warnings-as-errors, CTest, process-adapter smoke tests, and publishes a compressed Linux runtime package plus its SHA-256 file as workflow artifacts.

## Usage

```sh
koronos-host info
koronos-host profile
koronos-host run -- /usr/bin/id -u
```

Install the binary under `~/.local/bin` or `/usr/local/bin`. The Linux package also includes an optional `share/applications/voiceconnect-p2p.desktop` launcher and `voiceconnect-p2p` URI-handler registration for the separately installed VoiceConnect desktop client. The client executable must be installed independently and available as `voiceconnect`; LinuxKoronos does not bundle it or provide WebRTC/media transport. An optional user systemd probe unit is provided at `packaging/systemd/koronos-host-info.service`; it reports host runtime information and is not a long-running init replacement.

## Architecture and boundaries

```text
Linux bootloader → Linux kernel → systemd / user session
                                  │
                                  ▼
                         koronos-host supervisor
                                  │
                         explicit process adapter
                                  │
                         Linux-managed processes
```

The current host runtime does not replace Linux's kernel, scheduler, VFS, networking stack, device drivers, or systemd. A future Koronos host ABI/service layer can be added behind this boundary with separately versioned contracts.

### Native Koronos upstream integration boundary

The freestanding-kernel implementation continues in [ChimeraIIOS PR #320](https://github.com/amerhwitat/ChimeraIIOS/pull/320), currently on upstream branch `feat/koronos-newc-initramfs-parser-20261119` at `ad15e5ed3fc03236afa39f328019b8f31d8ff223`. That work adds a bounded newc/CRC-newc initramfs parser, an in-memory read-only archive namespace, bounded RAM `/tmp`, target initramfs validation, and a narrow bootstrap file syscall ABI.

Those components belong to the **freestanding Koronos kernel and native target launcher**. They are not LinuxKoronos host-runtime features and must not be represented as such: this repository delegates filesystem, process, memory, scheduling, and device behavior to the running Linux kernel. Shared command/provider catalogues and versioned host-service contracts may be reconciled here, but importing native-kernel source into this hosted adapter would not implement the corresponding host feature.

The upstream PR remains open and unmerged; this note records the integration boundary, not a claim that the PR's code is already present or tested in this repository.

## Not yet implemented

- Freestanding Koronos kernel boot, UEFI/BIOS boot, and native Live/Installer/Recovery init.
- Production installer disk-writing backend and recovery repair operations.
- Aurora Glass / Marine Blue native compositor and desktop session.
- Android/mobile OS image, device-specific signed boot bundles, and phone flashing.
- Full command/ISA provider catalogue, compatibility emulators, or multi-architecture bare-metal boot.

A successful Linux-hosted build validates only this Linux process runtime. It is not evidence that the separate ChimeraIIOS ISO or a phone-flashable image has passed its own runtime acceptance gates.

## Cross-platform command and userspace mapping

See [COMMAND_AND_USERSPACE_MAPPING.md](docs/COMMAND_AND_USERSPACE_MAPPING.md) for the Linux/POSIX, BSD, macOS, Windows CMD and PowerShell command reference, the Linux-userspace-to-Koronos layer map, evidence gates, and the hosted-runtime boundary.


## Shared Koronos userspace and desktop sources

This repository now builds the shared 50-entry Koronos/Chimera native multicall
command source as a **Linux-hosted POSIX program**. The command names are
symlinks to `bin/chimera-cmd`; the authoritative list is
`vendor/koronos/userspace/native-multicall-commands.txt`. CMake tests verify
the command dispatcher and representative commands. These host binaries are
not freestanding Koronos ELF programs and do not prove that the Koronos kernel
implements the Linux syscall ABI.

When GTK4 development files are installed, CMake also builds
`bin/koronos-desktop-shell`, a host GTK4 shell client with Aurora and Marine
personalities (the source also contains FreeXP and FreeWin11 personalities).
The reviewed UTF-8 Arabic command launcher registry is also staged with the userspace commands. These wrappers invoke allowlisted POSIX commands; they are not native shell built-ins. This is not a Koronos-native compositor. Native desktop acceptance still
requires a Koronos graphics/display/input backend and a persistent process
runtime. Browser previews and this Linux-host shell are not substitutes for
native boot screenshots.
