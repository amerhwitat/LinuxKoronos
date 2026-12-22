#!/usr/bin/env python3
"""Explicitly gated persistence test for a blank, disposable block device.

This tool never runs automatically at boot. It requires an operator-supplied
block device, a per-run token, and KORONOS_DISPOSABLE_DISK=YES. The device must
be a whole, unmounted, unpartitioned disk that is not backing the root mount.
"""
from __future__ import annotations
import argparse
import hashlib
import os
import stat
import subprocess
import sys
from pathlib import Path

BLOCK_SIZE = 4096
OFFSET = 1024 * 1024
MAGIC = b"KORONOS-DISPOSABLE-BLOCK-PERSISTENCE-V1\0"

def payload(token: str) -> bytes:
    seed = MAGIC + token.encode("utf-8")
    out = bytearray()
    counter = 0
    while len(out) < BLOCK_SIZE:
        out.extend(hashlib.sha256(seed + counter.to_bytes(4, "little")).digest())
        counter += 1
    return bytes(out[:BLOCK_SIZE])

def command(args: list[str]) -> str:
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT).strip()

def validate_device(device: Path) -> int:
    if os.environ.get("KORONOS_DISPOSABLE_DISK") != "YES":
        raise RuntimeError("refusing writes: set KORONOS_DISPOSABLE_DISK=YES only for a disposable test disk")
    resolved = device.resolve(strict=True)
    if not stat.S_ISBLK(resolved.stat().st_mode):
        raise RuntimeError(f"not a block device: {resolved}")
    kind = command(["lsblk", "-dnro", "TYPE", str(resolved)])
    if kind != "disk":
        raise RuntimeError(f"expected a whole disk, got TYPE={kind!r}")
    tree = command(["lsblk", "-nrpo", "PATH,TYPE,MOUNTPOINTS", str(resolved)])
    rows = [line.split(None, 2) for line in tree.splitlines() if line.strip()]
    if len(rows) != 1 or rows[0][1] != "disk":
        raise RuntimeError("disk must be unpartitioned; child partitions or mapped devices are refused")
    if len(rows[0]) > 2 and rows[0][2].strip():
        raise RuntimeError("disk is mounted; refusing to modify it")
    root_source = command(["findmnt", "-nro", "SOURCE", "/"]).split("[", 1)[0]
    try:
        root_chain = set(command(["lsblk", "-s", "-nrpo", "PATH", root_source]).splitlines())
    except subprocess.CalledProcessError:
        root_chain = {root_source}
    if str(resolved) in root_chain:
        raise RuntimeError("device backs the root filesystem; refusing to modify it")
    size = int(command(["blockdev", "--getsize64", str(resolved)]))
    if size < OFFSET + BLOCK_SIZE:
        raise RuntimeError("disposable disk is too small for the persistence sentinel")
    if command(["blockdev", "--getro", str(resolved)]) != "0":
        raise RuntimeError("device is read-only")
    return size

def run(device: Path, phase: str, token: str) -> None:
    size = validate_device(device)
    expected = payload(token)
    fd = os.open(device, os.O_RDWR | getattr(os, "O_SYNC", 0))
    try:
        if phase == "write":
            written = os.pwrite(fd, expected, OFFSET)
            if written != BLOCK_SIZE:
                raise RuntimeError(f"short block write: {written}/{BLOCK_SIZE}")
            os.fsync(fd)
            observed = os.pread(fd, BLOCK_SIZE, OFFSET)
            if observed != expected:
                raise RuntimeError("read-after-write verification failed")
            print(f"KORONOS_HWTEST BLOCK_RW=PASS bytes={BLOCK_SIZE} offset={OFFSET} disk_bytes={size}")
            print("KORONOS_HWTEST BLOCK_PERSIST=PENDING reboot_and_run_verify")
        else:
            observed = os.pread(fd, BLOCK_SIZE, OFFSET)
            if observed != expected:
                raise RuntimeError("persistence sentinel mismatch after reboot")
            # A matching sentinel proves the earlier write phase completed on
            # this same disposable disk and survived the intervening reboot.
            print(f"KORONOS_HWTEST BLOCK_RW=PASS detail=previous_write_sentinel_verified")
            print(f"KORONOS_HWTEST BLOCK_PERSIST=PASS bytes={BLOCK_SIZE} offset={OFFSET} disk_bytes={size}")
    finally:
        os.close(fd)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", type=Path)
    parser.add_argument("--phase", choices=("write", "verify"))
    parser.add_argument("--token")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        sample = payload("ci-self-test")
        assert len(sample) == BLOCK_SIZE and sample == payload("ci-self-test")
        assert sample != payload("different-token")
        print("disposable block acceptance payload self-test: PASS")
        return 0
    if not args.device or not args.phase or not args.token or len(args.token) > 128:
        parser.error("--device, --phase and --token are required (or use --self-test)")
    try:
        run(args.device, args.phase, args.token)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"disposable block acceptance: FAIL: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
