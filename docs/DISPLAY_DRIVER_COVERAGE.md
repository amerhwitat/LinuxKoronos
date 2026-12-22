# LinuxKoronos display / GPU driver coverage (Linux-hosted)

LinuxKoronos runs on the Linux host kernel and Xorg/userspace. Display and GPU
support therefore comes from distribution-packaged Linux kernel DRM/KMS drivers,
firmware, and Xorg/Mesa userspace shipped in the live image. This is **not**
Koronos-native display/GPU driver support.

## CI / manifest gate

- `config/package-lists/linuxkoronos-display-drivers.list.chroot` is the source manifest.
- `tools/verify-display-driver-bundle.sh` validates required/fallback package names are present.
- `.github/workflows/hosted-runtime-live-iso.yml` runs the manifest gate and verifies representative display packages are installed in the built live squashfs (`dpkg` status) alongside NIC packages.
- This is manifest/CI evidence only; it is not booted physical-hardware display acceptance.

## Generic fallback (boot-safety baseline)

The display package manifest keeps generic fallback drivers present:

- `xserver-xorg-video-vesa` (VESA fallback)
- `xserver-xorg-video-fbdev` (framebuffer fallback)
- `xserver-xorg-video-all` (meta-package for available Xorg DDX drivers)

These are the intended safe fallback path for Live/Installer/Recovery when a
hardware-specific Xorg/DRM path is unavailable. They do **not** guarantee
acceleration, specific modes, or physical-hardware success.

## Hardware-specific packages (best-effort, Linux-hosted)

The manifest also includes common hardware-specific Xorg userspace drivers and
selected firmware where Debian packages them (AMD/ATI, Intel, Nouveau, QXL,
VMware). Actual support depends on the booted Debian kernel, firmware, device
IDs, and hardware behavior.

## Verification (manual, on a booted image)

```sh
lspci -nnk | grep -EA3 'VGA|3D|Display'
lsmod | grep -E 'amdgpu|i915|nouveau|vmwgfx|bochs|qxl'
Xorg -version || true
ls /usr/lib/xorg/modules/drivers
dmesg | grep -Ei 'drm|gpu|modeset|vesa|fb'
```

Record the exact hardware model, PCI ID, bound kernel module, Xorg driver used,
and whether the display reached the Live/Installer/Recovery target. Do not
claim physical-hardware acceptance without that evidence.

## Boundary

Linux `.ko`/DRM/KMS modules used by LinuxKoronos must never be loaded into the
freestanding Koronos kernel used by ChimeraIIOS or OctavianOS. Native Koronos
GPU/display ports require source/license review, ABI adaptation, mode-setting
bring-up, and hardware acceptance evidence.
