# LinuxKoronos — Linux-hosted Koronos edition

LinuxKoronos is a hosted Koronos runtime for Linux builders and Linux workstations. It runs as an ordinary, unprivileged Linux process. **Linux remains the operating-system kernel** and continues to provide scheduling, virtual memory, filesystems, networking, and hardware drivers. This edition is not the freestanding Koronos microkernel and does not claim bare-metal boot capability.

## Implemented runtime (0.1.0)

- **Host discovery:** reports the Linux kernel release and host machine architecture using `uname(2)`.
- **Host profile:** explicitly identifies host-managed services and states that bare-metal kernel execution is not active.
- **Process adapter:** starts a named executable with an explicit argument vector using `fork(2)` and `execvp(3)`; it does not invoke a shell.
- **Desktop profile launcher:** validates Aurora, Marine, FreeXP or FreeWin11 and can launch the separately installed `octavian-desktop-shell` with a fixed argument vector. Its plan explicitly reports `linux-hosted-process` and `koronos_native_claim=false`.
- **Exit propagation:** waits for the child, retries interrupted waits, and propagates exit status or signal-derived status.
- **Read-only network diagnostics:** DNS resolution and HTTPS checks against independent endpoints; optional public-IP/ISP lookup only with `--public-ip`.
- **Browser/settings launchers:** opens web search, the desktop network panel, and VPN/network settings where the Linux desktop provides supported launchers.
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
koronos-host web-search Linux networking documentation
koronos-host network-settings
koronos-host vpn-settings
koronos-host netdiag
koronos-host netdiag --public-ip
```

`netdiag` checks DNS and two HTTPS endpoints, and reports whether standard proxy environment variables are present without exposing their values. `--public-ip` explicitly contacts ipinfo.io and prints its returned IP/ASN metadata; this shares the public IP with that provider. A failed endpoint alone does not establish ISP blocking. VPN settings are opened for the user to configure; the command does not create VPN profiles or change routing. `web-search` opens DuckDuckGo in the default browser. These launchers require an appropriate desktop session and `xdg-open` / GNOME Network settings where applicable.\n\nInstall the binary under `~/.local/bin` or `/usr/local/bin`. The Linux package also includes an optional `share/applications/voiceconnect-p2p.desktop` launcher and `voiceconnect-p2p` URI-handler registration for the separately installed VoiceConnect desktop client. The client executable must be installed independently and available as `voiceconnect`; LinuxKoronos does not bundle it or provide WebRTC/media transport. An optional user systemd probe unit is provided at `packaging/systemd/koronos-host-info.service`; it reports host runtime information and is not a long-running init replacement.
koronos-host desktop --profile aurora --plan
koronos-host desktop --profile marine --launch
```

Install the binary under `~/.local/bin` or `/usr/local/bin`. The Linux package also installs a credential-free `share/voiceconnect/voiceconnect.json` profile and an optional `share/applications/voiceconnect-p2p.desktop` launcher for the separately installed VoiceConnect desktop client. The client executable must be installed independently and available as `voiceconnect`; LinuxKoronos does not bundle it or provide WebRTC/media transport. See [VoiceConnect ICE/TURN integration](docs/VOICECONNECT_ICE_TURN_INTEGRATION.md) for the authenticated rendezvous, ephemeral TURN credential, peer-approval and acceptance contract. An optional user systemd probe unit is provided at `packaging/systemd/koronos-host-info.service`; it reports host runtime information and is not a long-running init replacement.

## Shared userspace utilities

- **chm-dither:** a clean-room C++17 RGB555-to-RGB332 ordered-dither utility with bounds checks and a self-test. It adapts the use case described by the supplied W2K-ASM DITH775.ASM reference; it is not a bit-for-bit translation of Windows assembly and is not a kernel driver.
- **chm-node-mesh:** an opt-in mutual-TLS metadata exchange client/server. Peers require explicit approval, CA validation and certificate fingerprint pinning. Model/driver metadata is stored in JSON; model weights, driver binaries, private keys and user data are never exchanged. The service binds to localhost by default and does not scan networks.

These tools run in the Linux-hosted userspace. They do not implement a freestanding Koronos network stack or display driver.
## Desktop GUI

A Tkinter desktop console is available at `desktop/koronos_gui.py`. It exposes the implemented host information/profile commands and a bounded, explicit local process runner. It launches argument vectors without a shell and does not elevate privileges. Run it with `python3 desktop/koronos_gui.py`; set `KORONOS_HOST` if the runtime binary is not on PATH. The Linux package includes the GUI source and a desktop entry; the host must provide Python Tk support.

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

The current host runtime does not replace Linux's kernel, scheduler, VFS, networking stack, device drivers, or systemd. The desktop profile launcher is only an opt-in Linux process wrapper; it does not create a Koronos-native compositor, kernel session, or display/input driver. A future Koronos host ABI/service layer can be added behind this boundary with separately versioned contracts.

## Native Koronos upstream integration boundary

The freestanding kernel and native userspace bootstrap are maintained in
[ChimeraIIOS](https://github.com/amerhwitat/ChimeraIIOS). The initramfs and
bootstrap file-ABI work formerly tracked by [PR #320](https://github.com/amerhwitat/ChimeraIIOS/pull/320)
was merged on 2026-11-25 as
[3a46e53](https://github.com/amerhwitat/ChimeraIIOS/commit/3a46e53a909b0bda077a60a345d6ce838dbb2671).
It adds a bounded newc/CRC-newc parser, a read-only in-memory archive namespace,
bounded RAM `/tmp`, target CPIO validation and a narrow bootstrap file syscall
ABI. This is a bootstrap foundation, not a general VFS or production process
supervisor. See [NATIVE_KORONOS_STATUS.md](docs/NATIVE_KORONOS_STATUS.md)
for the remaining native acceptance gates.

These native-kernel components are not LinuxKoronos host-runtime features:
this repository continues to delegate filesystem, process, memory, scheduling,
and device behavior to the running Linux kernel.

## Not yet implemented in this hosted repository

- Freestanding native desktop/session services, general VFS, persistent storage, full process supervision and installer/recovery transactions (tracked upstream in ChimeraIIOS).
- Aurora Glass / Marine Blue native compositor and desktop session in this Linux-hosted runtime.
- Android/mobile OS image, device-specific signed boot bundles, and phone flashing.
- Full command/ISA provider catalogue, compatibility emulators, or multi-architecture bare-metal boot.

A successful Linux-hosted build validates only this Linux process runtime. It is not evidence that the separate ChimeraIIOS ISO or a phone-flashable image has passed its own runtime acceptance gates.

## Cross-platform command and userspace mapping

See [COMMAND_AND_USERSPACE_MAPPING.md](docs/COMMAND_AND_USERSPACE_MAPPING.md) for the Linux/POSIX, BSD, macOS, Windows CMD and PowerShell command reference, the Linux-userspace-to-Koronos layer map, evidence gates, and the hosted-runtime boundary.


## Browser desktop preview

The optional `desktop/web-shell/` is a six-profile browser preview with selectable
ChimeraIIOS, OctavianOS, Aurora, Koronos, Nova and Mobile OS themes. It includes
icon selection/open/properties gestures, large/medium/small views, Ctrl+wheel
resizing, drag/drop shortcuts, taskbar orientation, opacity, RTL layout and
scrollable desktop/window surfaces.

This is a browser preview only. Linux remains the host kernel and continues to
own processes, scheduling, storage, networking and device drivers; the preview
does not execute terminal commands or claim a native Koronos desktop session.
