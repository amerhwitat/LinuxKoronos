#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
list="$root/config/package-lists/linuxkoronos-network-drivers.list.chroot"
test -s "$list"
# NetworkManager is intentionally not required: live-build's SysV init transition
# removes it in this image. Validate the installed supplicant, radio controls,
# kernel and firmware packages that the ISO actually retains.
required=(linux-image-amd64 firmware-linux firmware-realtek firmware-iwlwifi firmware-atheros firmware-brcm80211 firmware-qcom-soc firmware-libertas firmware-misc-nonfree firmware-bnx2 firmware-bnx2x firmware-cavium firmware-myricom firmware-netronome firmware-netxen firmware-qlogic firmware-ti-connectivity wpasupplicant iw rfkill wireless-regdb ethtool pciutils usbutils)
for package in "${required[@]}"; do
  grep -Fxq "$package" "$list" || { echo "missing required NIC package: $package" >&2; exit 1; }
done
echo "LinuxKoronos NIC package manifest: PASS"
