#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
list="$root/config/package-lists/linuxkoronos-display-drivers.list.chroot"
test -s "$list"
# Linux-hosted edition: validate the Debian Xorg/DRM userspace and firmware
# packages selected for generic display fallback. This does not claim
# Koronos-native GPU support or acceleration on physical hardware.
required=(
  xserver-xorg-video-all
  xserver-xorg-video-vesa
  xserver-xorg-video-fbdev
  xserver-xorg-video-amdgpu
  xserver-xorg-video-ati
  xserver-xorg-video-intel
  xserver-xorg-video-nouveau
  xserver-xorg-video-qxl
  xserver-xorg-video-vmware
  mesa-utils
  firmware-amd-graphics
)
for package in "${required[@]}"; do
  grep -Fxq "$package" "$list" || { echo "missing required display package: $package" >&2; exit 1; }
done
# Generic fallback must remain present.
for fallback in xserver-xorg-video-vesa xserver-xorg-video-fbdev; do
  grep -Fxq "$fallback" "$list" || { echo "missing generic display fallback: $fallback" >&2; exit 1; }
done
echo "LinuxKoronos display package manifest: PASS"
