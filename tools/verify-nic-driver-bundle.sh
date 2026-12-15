#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
list="$root/config/package-lists/linuxkoronos-network-drivers.list.chroot"
test -s "$list"
required=(linux-image-amd64 firmware-linux firmware-realtek firmware-iwlwifi firmware-atheros firmware-brcm80211 firmware-mediatek firmware-misc-nonfree network-manager wpasupplicant ethtool pciutils usbutils)
for package in "${required[@]}"; do
  grep -Fxq "$package" "$list" || { echo "missing required NIC package: $package" >&2; exit 1; }
done
echo "LinuxKoronos NIC package manifest: PASS"
