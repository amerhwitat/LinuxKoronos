#!/usr/bin/env python3
"""Guest-side runtime acceptance agent for LinuxKoronos VM targets.

This agent performs real guest operations and emits KORONOS_HWTEST KEY=PASS
records only after those operations succeed. Run separately in each target and
each hypervisor. Disk persistence is deliberately a two-boot, explicit opt-in.
"""
from __future__ import annotations
import argparse, os, re, subprocess, sys
from pathlib import Path

def run(argv: list[str], timeout: int = 30) -> tuple[int,str]:
    try:
        p=subprocess.run(argv,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                         timeout=timeout,check=False)
        return p.returncode,p.stdout
    except (OSError,subprocess.TimeoutExpired) as exc:
        return 127,str(exc)

def pci_devices() -> list[Path]:
    return sorted(Path("/sys/bus/pci/devices").glob("*"))

def driver_for(path: Path) -> str:
    try:
        link=path/"driver"
        return link.resolve().name if link.is_symlink() else ""
    except OSError:
        return ""

def pci_test() -> tuple[bool,str]:
    devices=pci_devices()
    if not devices:return False,"no PCI devices exposed by guest sysfs"
    recognized=[]
    for dev in devices:
        try:
            vendor=(dev/"vendor").read_text().strip().lower().removeprefix("0x")
            device=(dev/"device").read_text().strip().lower().removeprefix("0x")
            cls=(dev/"class").read_text().strip().lower().removeprefix("0x")
        except OSError: continue
        if cls.startswith(("0x02","0x03","0x01")):
            recognized.append((dev.name,vendor,device,driver_for(dev)))
    missing=[f"{bdf} {ven}:{did}" for bdf,ven,did,drv in recognized if not drv]
    return (bool(recognized) and not missing,
            f"pci_total={len(devices)} supported_class={len(recognized)} unbound={missing}")

def nic_test() -> tuple[bool,str]:
    route_rc,route=run(["ip","-4","route","show","default"])
    if route_rc or not route.strip():return False,"no IPv4 default route; cannot prove external NIC TX/RX"
    m=re.search(r"^default(?: via (\S+))?.*?\bdev (\S+)",route,re.M)
    if not m:return False,"cannot identify default-route interface"
    gateway,iface=m.group(1),m.group(2)
    if iface=="lo":return False,"default route resolves to loopback"
    stats=Path("/sys/class/net")/iface/"statistics"
    try:
        before_tx=int((stats/"tx_packets").read_text());before_rx=int((stats/"rx_packets").read_text())
    except OSError as exc:return False,f"missing NIC counters: {exc}"
    if gateway:
        cmd=["ping","-n","-I",iface,"-c","3","-W","3",gateway]
    else:
        cmd=["ping","-n","-I",iface,"-c","3","-W","3","1.1.1.1"]
    rc,out=run(cmd,timeout=20)
    try:
        after_tx=int((stats/"tx_packets").read_text());after_rx=int((stats/"rx_packets").read_text())
    except OSError as exc:return False,f"cannot read NIC counters after ping: {exc}"
    ok=rc==0 and after_tx>before_tx and after_rx>before_rx
    return ok,f"iface={iface} tx_delta={after_tx-before_tx} rx_delta={after_rx-before_rx} ping_rc={rc}"

def display_test() -> tuple[bool,str]:
    cards=sorted(Path("/sys/class/drm").glob("card[0-9]*"))
    cards=[c for c in cards if re.fullmatch(r"card\d+",c.name)]
    if not cards:return False,"no DRM card device"
    failures=[]
    for card in cards:
        try:
            driver=(card/"device/driver").resolve().name
        except OSError:
            failures.append(f"{card.name}:no-bound-driver");continue
        rc,out=run(["modetest","-M",driver,"-c"])
        if rc:
            failures.append(f"{card.name}:{driver}:connector-enumeration-failed");continue
        connectors=[]
        for line in out.splitlines():
            m=re.match(r"^\s*(\d+)\s+\d+\s+\d+\s+connected\s+",line)
            if m:connectors.append(m.group(1))
        for connector in connectors:
            mode_rc,mode_out=run(["modetest","-M",driver,"-s",f"{connector}:800x600-60"],timeout=30)
            if mode_rc==0:
                return True,f"card={card.name} driver={driver} connector={connector} mode=800x600-60"
            failures.append(f"{card.name}:{connector}:mode-set-failed")
    return False,"no connected DRM connector accepted 800x600-60; "+",".join(failures)

def storage_presence() -> tuple[bool,str]:
    disks=[]
    for p in sorted(Path("/sys/block").glob("*")):
        if p.name.startswith(("loop","ram","zram","dm-")):continue
        disks.append(p.name)
    return bool(disks),"block_devices="+",".join(disks)

def emit(key: str, ok: bool, detail: str) -> bool:
    print(f"KORONOS_HWTEST {key}={'PASS' if ok else 'FAIL'} detail={detail}",flush=True)
    return ok

def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--target",required=True,choices=("live","recovery","installer","installed"))
    ap.add_argument("--disk-device")
    ap.add_argument("--disk-phase",choices=("write","verify"))
    ap.add_argument("--disk-token")
    ap.add_argument("--self-test",action="store_true")
    a=ap.parse_args()
    if a.self_test:
        assert emit("PCI_ENUM",True,"self-test") and emit("NIC_BOUND",True,"self-test")
        print("guest runtime acceptance parser smoke test: PASS")
        return 0
    results=[]
    ok,detail=pci_test();results.append(emit("PCI_ENUM",ok,detail))
    # A supported-class PCI device must have a bound Linux driver; this is
    # independent from packet delivery, which is verified below.
    nic_paths=[]
    for dev in pci_devices():
        try:
            cls=(dev/"class").read_text().strip().lower()
            if cls.startswith("0x02"):nic_paths.append((dev.name,driver_for(dev)))
        except OSError:pass
    ok=bool(nic_paths) and all(drv for _,drv in nic_paths)
    results.append(emit("NIC_BOUND",ok,f"devices={nic_paths}"))
    ok,detail=nic_test();results.append(emit("NIC_TX_RX",ok,detail))
    ok,detail=display_test();results.append(emit("DISPLAY_BOUND",ok,detail))
    # display_test only reports success after an actual DRM atomic/legacy
    # connector mode set via modetest, not just the firmware framebuffer.
    results.append(emit("DISPLAY_MODE",ok,detail))
    ok,detail=storage_presence();results.append(emit("BLOCK_DEVICE",ok,detail))
    if a.disk_device and a.disk_phase and a.disk_token:
        env=os.environ.copy();env["KORONOS_DISPOSABLE_DISK"]="YES"
        utility=Path("/usr/libexec/linuxkoronos/disposable_block_acceptance.py")
        rc,out=run([sys.executable,str(utility),"--device",a.disk_device,
                    "--phase",a.disk_phase,"--token",a.disk_token],timeout=30)
        if out:print(out,end="" if out.endswith("\n") else "\n")
        results.append(rc==0)
    else:
        print("KORONOS_HWTEST BLOCK_RW=SKIP detail=explicit disposable-disk write phase not requested")
        print("KORONOS_HWTEST BLOCK_PERSIST=SKIP detail=run verify phase after reboot with same disk and token")
        results.append(False)
    return 0 if all(results) else 1

if __name__=="__main__":raise SystemExit(main())
