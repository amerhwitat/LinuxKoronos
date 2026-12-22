#!/usr/bin/env python3
"""Detect and bind supported VMware/QEMU PCI drivers on LinuxKoronos.

Safe in live, installer, recovery and installed targets. It loads only
in-kernel modules selected by explicit PCI IDs. It never partitions, mounts,
formats, or writes to discovered block devices.
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "LINUXKORONOS-GUEST-HARDWARE-1"
TARGETS = {"live", "installer", "recovery", "installed", "auto"}
# PCI vendor/device -> category, module. IDs are matched against sysfs, not
# assumed from a hypervisor label.
DEVICES = {
    ("15ad","07b0"): ("nic","vmxnet3"),
    ("8086","100f"): ("nic","e1000"),
    ("8086","10d3"): ("nic","e1000e"),
    ("1af4","1000"): ("nic","virtio_net"),
    ("1af4","1041"): ("nic","virtio_net"),
    ("15ad","0405"): ("display","vmwgfx"),
    ("1af4","1050"): ("display","virtio_gpu"),
    ("1b36","0100"): ("display","qxl"),
    ("1234","1111"): ("display","bochs_drm"),
    ("15ad","07c0"): ("storage","vmw_pvscsi"),
    ("1af4","1001"): ("storage","virtio_blk"),
    ("1af4","1042"): ("storage","virtio_blk"),
    ("1af4","1048"): ("storage","virtio_scsi"),
    ("1b36","0010"): ("storage","nvme"),
    ("8086","2922"): ("storage","ahci"),
    ("1000","0030"): ("storage","mptspi"),
}

def read(p: Path) -> str:
    try: return p.read_text().strip().lower()
    except OSError: return ""

def run(args: list[str]) -> tuple[int,str]:
    try:
        p = subprocess.run(args, text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=15, check=False)
        return p.returncode, p.stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)

def bound_driver(dev: Path) -> str:
    link = dev / "driver"
    try:
        if link.is_symlink(): return link.resolve().name
    except OSError: pass
    return ""

def probe(target: str, sysfs: Path, dry_run: bool) -> dict:
    if target == "auto":
        cmdline = read(Path("/proc/cmdline"))
        if "boot=live" in cmdline or "live" in cmdline.split():
            target = "live"
        elif "koronos.target=installer" in cmdline or "boot_target=installer" in cmdline:
            target = "installer"
        elif "koronos.target=recovery" in cmdline or "boot_target=recovery" in cmdline:
            target = "recovery"
        else:
            target = "installed"
    if target == "auto":
        marker = read(Path("/run/koronos/boot-target")) or read(Path("/etc/koronos/boot-target-default"))
        cmdline = read(Path("/proc/cmdline"))
        if marker in {"live", "installer", "recovery", "installed"}:
            target = marker
        elif "boot=live" in cmdline:
            target = "live"
        elif "koronos.target=installer" in cmdline or "boot_target=installer" in cmdline:
            target = "installer"
        elif "koronos.target=recovery" in cmdline or "boot_target=recovery" in cmdline:
            target = "recovery"
        else:
            target = "installed"
    if target not in TARGETS: raise ValueError(f"invalid target: {target}")
    records = []
    for dev in sorted((sysfs / "bus/pci/devices").glob("*")):
        vendor, device = read(dev/"vendor").removeprefix("0x"), read(dev/"device").removeprefix("0x")
        match = DEVICES.get((vendor,device))
        if not match: continue
        category, module = match
        before = bound_driver(dev)
        rc, output = (0,"dry-run") if dry_run or before else run(["modprobe", module])
        after = bound_driver(dev)
        records.append({
            "pci_address":dev.name, "vendor":vendor, "device":device,
            "category":category, "expected_module":module,
            "bound_driver_before":before or None, "bound_driver_after":after or None,
            "module_load_exit":rc, "module_load_output":output,
            "bound":bool(after), "status":"bound" if after else ("load_failed" if rc else "not_bound"),
        })
    return {
        "schema":SCHEMA, "timestamp":datetime.now(timezone.utc).isoformat(),
        "target":target, "mode":"dry-run" if dry_run else "load-supported-modules",
        "hypervisor":read(Path("/sys/class/dmi/id/sys_vendor")) or "unknown",
        "devices":records,
        "summary":{k:sum(1 for d in records if d["category"]==k) for k in ("nic","display","storage")},
        "safety":{"storage_writes":False,"partitioning":False,"formatting":False,
                  "network_configuration":False},
    }

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--target",required=True,choices=sorted(TARGETS))
    ap.add_argument("--sysfs",default="/sys")
    ap.add_argument("--output",default="/run/linuxkoronos-guest-hardware.json")
    ap.add_argument("--dry-run",action="store_true")
    a=ap.parse_args()
    report=probe(a.target,Path(a.sysfs),a.dry_run)
    payload=json.dumps(report,indent=2,sort_keys=True)+"\n"
    out=Path(a.output)
    try:
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(payload)
    except OSError as exc:
        print(f"cannot write report {out}: {exc}",file=sys.stderr); return 2
    for d in report["devices"]:
        print(f'{d["category"]}: {d["pci_address"]} {d["vendor"]}:{d["device"]} '
              f'{d["expected_module"]} -> {d["status"]}')
    print(f'linuxkoronos-guest-hardware: target={a.target} devices={len(report["devices"])} report={out}')
    # Nonzero only when a detected supported device could not bind. Absence is
    # normal on bare metal and must not block recovery or installation.
    return 1 if any(d["status"]=="load_failed" for d in report["devices"]) else 0

if __name__=="__main__": raise SystemExit(main())
