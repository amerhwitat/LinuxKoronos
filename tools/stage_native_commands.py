#!/usr/bin/env python3
"""Create the multicall command symlink farm from the canonical manifest."""
import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--destdir", type=Path, required=True)
    args = parser.parse_args()
    binary = args.binary.resolve()
    if not binary.is_file():
        raise SystemExit(f"missing multicall binary: {binary}")
    args.destdir.mkdir(parents=True, exist_ok=True)
    for raw in args.manifest.read_text(encoding="utf-8").splitlines():
        name = raw.split("#", 1)[0].strip()
        if not name:
            continue
        link = args.destdir / name
        if link.exists() or link.is_symlink():
            link.unlink()
        link.symlink_to(binary.name)
    print(f"Staged {sum(1 for line in args.manifest.read_text(encoding='utf-8').splitlines() if line.split('#', 1)[0].strip())} native command links")

if __name__ == "__main__":
    main()
