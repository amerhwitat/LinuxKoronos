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
