# LinuxKoronos NIC driver coverage

LinuxKoronos runs on the Linux host kernel. Its NIC support therefore comes
from distribution-packaged Linux kernel modules and firmware shipped in the
live image; it does not convert Linux modules into Koronos modules.

The live image package list installs the Debian amd64 kernel, common Ethernet/Wi-Fi firmware, NetworkManager, WPA supplicant, `iw`, `rfkill`, and the wireless regulatory database for
common Ethernet and Wi-Fi families:

- Realtek Ethernet and Wi-Fi: r8169, rtw88/rtw89 firmware families.
- Intel Ethernet and Wi-Fi: e1000e, igb, igc, ixgbe, i40e/ice and iwlwifi
  families, as supported by the selected Debian kernel build.
- Broadcom Ethernet/Wi-Fi: tg3/bnx2-family support and brcm firmware packages
  where provided by Debian.
- Qualcomm/Atheros: alx/ath9k/ath10k/ath11k firmware where provided.
- MediaTek: mt76 firmware where provided.
- USB Ethernet: CDC-ECM/NCM and vendor drivers available in the Debian kernel.
- Virtual networking: virtio-net and other drivers enabled by the Debian kernel.

Package availability and exact hardware support are distribution/kernel-version
specific. This package list does not promise every device ID, firmware blob, or
feature is supported. Runtime verification must record PCI/USB IDs, bound
module, firmware load result, link state, and kernel release.

Useful verification commands on a booted image:

```sh
uname -r
lspci -nnk
lsusb
ip -br link
ethtool -i <interface>
iw dev
rfkill list
dmesg | grep -Ei 'firmware|eth|wlan|wifi|link'
```

This edition inherits the Linux host kernel's network drivers. The same Linux
`.ko` binaries must never be loaded into the freestanding Koronos kernel used
by ChimeraIIOS or OctavianOS. Native Koronos ports require source/license review,
ABI adaptation, exact device matching, DMA/interrupt/hotplug/reset testing, and
hardware acceptance before being called native-supported.
