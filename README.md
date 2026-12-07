# LinuxKoronos — Linux-hosted Koronos edition

LinuxKoronos is a hosted Koronos runtime for Linux builders and Linux workstations. It runs as an ordinary, unprivileged Linux process. **Linux remains the operating-system kernel** and continues to provide scheduling, virtual memory, filesystems, networking, and hardware drivers. This edition is not the freestanding Koronos microkernel and does not claim bare-metal boot capability.

## Implemented runtime (0.1.0)

- **Host discovery:** reports the Linux kernel release and host machine architecture using `uname(2)`.
- **Host profile:** explicitly identifies host-managed services and states that bare-metal kernel execution is not active.
- **Process adapter:** starts a named executable with an explicit argument vector using `fork(2)` and `execvp(3)`; it does not invoke a shell.
- **Exit propagation:** waits for the child, retries interrupted waits, and propagates exit status or signal-derived status.
- **Unprivileged by default:** no sudo, raw-device writes, filesystem mounts, bootloader changes, or implicit device permissions.
- **Arabic/English profile catalogue:** `share/chimera/i18n/arabic-english-session.conf` documents an opt-in `en_US.UTF-8` host session, `us,ara` layout pair, `Super+Space` switching convention and RTL/LTR behavior. `share/chimera/fonts/font-packages.json` catalogs redistributable font families and license provenance. Linux still loads the fonts/input-method packages; this hosted adapter does not install a desktop font stack itself.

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

## Trusted node fabric (host-side)

The optional mutual-TLS node-fabric service is packaged under `share/chimera/` and documented in [NODE_FABRIC_HOST_ADAPTER.md](docs/NODE_FABRIC_HOST_ADAPTER.md). It supports explicit peer approval, independent model-information consent, topology maps and JSON knowledge exchange. This uses Linux networking and is not a native Koronos NIC driver or network stack.

## Kali tools catalogue

Official Kali tools and package-group links, plus the package provenance, licence, architecture and authorized-lab safety contract, are documented in [KALI_TOOLS_CATALOG.md](docs/KALI_TOOLS_CATALOG.md). The catalogue is not a claim that Kali packages run natively on Koronos.

## Cross-platform command and userspace mapping

See [COMMAND_AND_USERSPACE_MAPPING.md](docs/COMMAND_AND_USERSPACE_MAPPING.md) for the Linux/POSIX, BSD, macOS, Windows CMD and PowerShell command reference, the Linux-userspace-to-Koronos layer map, evidence gates, and the hosted-runtime boundary.
