# Native Koronos framebuffer ownership boundary

Status: upstream implementation in progress; this repository is not the native Koronos kernel.

The 800x600x32 RGB Multiboot2 framebuffer request and the first native loading-surface renderer live in the ChimeraIIOS kernel source. OctavianOS carries the same files under its vendored Chimera source tree. LinuxKoronos is a Linux-hosted adapter and must not claim to initialize firmware GOP/VBE state, parse the native kernel's Multiboot2 handoff, or render the pre-userspace boot splash.

Upstream change set:
- ChimeraIIOS PR #407: https://github.com/amerhwitat/ChimeraIIOS/pull/407
- OctavianOS PR #306: https://github.com/amerhwitat/OctavianOS/pull/306

The native renderer currently:
- requests 800x600x32 through the Multiboot2 framebuffer header tag;
- accepts only a validated RGB framebuffer in the first 4 GiB identity map;
- checks dimensions, pitch, pixel masks, and address bounds;
- draws a native loading surface and updates its progress bar during kernel initialization;
- falls back to VGA text if firmware/GRUB does not provide a supported framebuffer.

This is an early-boot framebuffer path only. It is not Xorg, Wayland, Aurora, VNC, SSH, a process supervisor, or proof of a graphical desktop session. BIOS and UEFI QEMU traces must independently prove the selected framebuffer mode and visible output before this is accepted.

The Linux-hosted adapter should continue using its host display stack and must not conflate that runtime with the freestanding Koronos boot path.

## Session console and keyboard integration update

The upstream ChimeraIIOS feature branch now also contains a framebuffer-backed ring-3 text console. PID 1's verified userspace-ready handshake transitions the display from the loading surface to a live-session console; user writes, line echo, backspace and scrolling are rendered into the firmware-selected RGB framebuffer.

The ChimeraIIOS feature branch also carries the PS/2 set-1 IRQ1 input path. The scheduler software-yield gate uses reserved vector 0xF1, leaving legacy PIC IRQ1 at vector 0x21 available for keyboard input. The dedicated keyboard change is tracked in ChimeraIIOS PR #408 and mirrored into PR #407's current integration branch.

OctavianOS has the framebuffer console implementation synchronized, but its vendored keyboard/console input stack is not yet at parity. LinuxKoronos remains a Linux-hosted adapter and must not claim either native firmware initialization or native PS/2 interrupt ownership.

This console is a framebuffer text session, not an Xorg server, Wayland compositor, Aurora desktop, VNC service, or SSH daemon. Those services remain blocked on a production native process lifecycle, VFS/exec support, network sockets, and service supervision.

## Init.mp4 native fallback sequence

The ChimeraIIOS and OctavianOS native boot pipelines now convert the canonical Init.mp4 into twelve 800x600 RGB24 frames, package them as a bounded `Init.frames` Multiboot2 module, and pass that module to every Koronos Live/Installer/Recovery GRUB handoff. The kernel validates the sequence header, dimensions, pixel format, frame count, payload length, and physical-address bounds before rendering frames to the firmware-selected framebuffer.

GRUB retains its own PNG frame-sequence fallback before the menu. The native kernel playback is a separate stage after Multiboot2 module discovery. This is visual boot animation, not a video decoder or desktop compositor.
