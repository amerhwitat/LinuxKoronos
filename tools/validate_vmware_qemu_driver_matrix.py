#!/usr/bin/env python3
"""Check VMware/QEMU driver inventory and Linux guest package declarations."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "drivers/virtualization/vmware-qemu-device-matrix.json"
NETWORK = ROOT / "config/package-lists/linuxkoronos-network-drivers.list.chroot"
DISPLAY = ROOT / "config/package-lists/linuxkoronos-display-drivers.list.chroot"
GUEST = ROOT / "config/package-lists/linuxkoronos-virtual-guest.list.chroot"

def main() -> None:
    data = json.loads(MATRIX.read_text(encoding="utf-8"))
    assert data["os"] == "LinuxKoronos"
    assert data["kernel_model"] == "Debian Linux hosted runtime"
    rows = data["devices"]
    assert {r["class"] for r in rows} >= {"nic", "display", "storage"}
    assert len(rows) >= 15
    ids = [(r["vendor_id"], r["device_id"]) for r in rows]
    assert len(ids) == len(set(ids)), "duplicate PCI IDs"
    assert all(r["status"] == "linux_kernel_module_expected_package_or_builtin_best_effort" for r in rows)
    network = NETWORK.read_text(encoding="utf-8")
    display = DISPLAY.read_text(encoding="utf-8")
    guest = GUEST.read_text(encoding="utf-8")
    for name in ("linux-image-amd64", "firmware-linux", "firmware-misc-nonfree"):
        assert name in network, f"missing network/kernel package: {name}"
    for name in ("xserver-xorg-video-vmware", "xserver-xorg-video-qxl", "xserver-xorg-video-fbdev"):
        assert name in display, f"missing display package: {name}"
    for name in ("open-vm-tools", "qemu-guest-agent", "spice-vdagent", "initramfs-tools"):
        assert name in guest, f"missing guest package: {name}"
    print(f"PASS: {len(rows)} VMware/QEMU virtual devices catalogued; Linux package manifests include guest support.")
    print("NOTE: this is a manifest check, not a booted VM driver acceptance test.")

if __name__ == "__main__":
    main()
