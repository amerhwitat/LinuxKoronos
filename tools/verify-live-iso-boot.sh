#!/usr/bin/env bash
# Boot the Debian-hosted LinuxKoronos live image under QEMU BIOS and UEFI.
# This validates the hosted image's boot path; it does not certify a
# freestanding Koronos kernel or native Koronos userspace.
set -euo pipefail
ISO="${1:?usage: verify-live-iso-boot.sh IMAGE.iso OUTPUT_DIR}"
OUT="${2:?usage: verify-live-iso-boot.sh IMAGE.iso OUTPUT_DIR}"
test -s "$ISO"
mkdir -p "$OUT"

run_boot() {
  local firmware="$1"
  local log="$OUT/qemu-$firmware-boot.log"
  local -a qemu=(qemu-system-x86_64 -machine pc -m 2048 -smp 2
    -cdrom "$ISO" -boot d -display none -serial "file:$log"
    -monitor none -no-reboot -no-shutdown)
  if [ "$firmware" = uefi ]; then
    local code="" vars=""
    for candidate in /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/OVMF/OVMF_CODE.fd /usr/share/edk2/ovmf/OVMF_CODE.fd; do
      if [ -f "$candidate" ]; then
        local vars_candidate="${candidate/CODE/VARS}"
        if [ -f "$vars_candidate" ]; then code="$candidate"; vars="$vars_candidate"; break; fi
      fi
    done
    if [ -z "$code" ] || [ -z "$vars" ]; then
      echo "ERROR: matching OVMF code/vars images not found" >&2
      find /usr/share -iname 'OVMF_*.fd' -print >&2 || true
      return 1
    fi
    cp "$vars" "$OUT/OVMF_VARS_$firmware.fd"
    qemu+=(-drive "if=pflash,format=raw,unit=0,readonly=on,file=$code"
           -drive "if=pflash,format=raw,unit=1,file=$OUT/OVMF_VARS_$firmware.fd")
  fi

  set +e
  timeout 180s "${qemu[@]}"
  local rc=$?
  set -e
  echo "QEMU $firmware exit=$rc (timeout 124 is expected for a running live system)"
  test -s "$log"
  grep -Eiq 'Linux version [0-9]' "$log"
  grep -Eiq 'Reached target.*(Multi-User System|Graphical Interface)' "$log"
  echo "LinuxKoronos hosted live image booted to systemd userspace under $firmware"
}

run_boot bios
run_boot uefi
