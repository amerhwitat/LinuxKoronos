#!/usr/bin/env bash
# Bootability smoke test for the Debian-hosted LinuxKoronos live ISO.
# This proves Linux/live-initramfs boot only; it does not prove native Koronos.
set -euo pipefail
ISO="${1:?usage: verify-hosted-live-iso.sh path/to/image.iso}"
ISO="$(realpath "$ISO")"
WORK="${RUNNER_TEMP:-$(mktemp -d)}/linuxkoronos-iso-boot"
mkdir -p "$WORK"
for tool in xorriso qemu-system-x86_64 timeout grep; do
  command -v "$tool" >/dev/null || { echo "missing required boot-test tool: $tool" >&2; exit 2; }
done
test -s "$ISO"
# Fail before starting QEMU if the ISO omits the live kernel, initramfs, or
# either firmware's removable-media boot loader.
xorriso -indev "$ISO" -report_el_torito plain > "$WORK/el-torito.txt" 2>&1
xorriso -osirrox on -indev "$ISO" -extract /live/vmlinuz "$WORK/vmlinuz" >/dev/null 2>&1
xorriso -osirrox on -indev "$ISO" -extract /live/initrd.img "$WORK/initrd.img" >/dev/null 2>&1
xorriso -osirrox on -indev "$ISO" -extract /isolinux/isolinux.bin "$WORK/isolinux.bin" >/dev/null 2>&1
xorriso -osirrox on -indev "$ISO" -extract /EFI/BOOT/BOOTX64.EFI "$WORK/BOOTX64.EFI" >/dev/null 2>&1
for f in "$WORK/vmlinuz" "$WORK/initrd.img" "$WORK/isolinux.bin" "$WORK/BOOTX64.EFI"; do
  test -s "$f" || { echo "required boot payload missing or empty: $f" >&2; exit 1; }
done
grep -qi 'El Torito' "$WORK/el-torito.txt" || { echo "ISO has no El Torito boot catalog" >&2; exit 1; }
boot_one() {
  local firmware="$1" log="$2" rc=0
  shift 2
  echo "Booting hosted live ISO with $firmware firmware..."
  timeout --signal=TERM 150s qemu-system-x86_64 \
    -machine q35 -m 4096 -smp 2 -cdrom "$ISO" -boot order=d \
    -display none -monitor none -serial "file:$log" -no-reboot -no-shutdown "$@" || rc=$?
  # timeout=124/143 is expected: QEMU is stopped after collecting the boot trace.
  if [[ "$rc" != 0 && "$rc" != 124 && "$rc" != 143 ]]; then
    echo "QEMU $firmware exited unexpectedly: $rc" >&2
    cat "$log" >&2 || true
    return 1
  fi
  if ! grep -Eiq 'Linux version|Run /init as init process|Debian GNU/Linux|login:' "$log"; then
    echo "QEMU $firmware did not reach the Linux/live userspace boot markers" >&2
    cat "$log" >&2 || true
    return 1
  fi
  grep -Ei 'Linux version|Run /init as init process|Debian GNU/Linux|login:' "$log" | tail -n 12
}
# BIOS path.
boot_one BIOS "$WORK/bios-serial.log"
# UEFI removable-media path using the runner's matching OVMF code/vars pair.
code="$(find /usr/share/OVMF -maxdepth 1 -type f -name 'OVMF_CODE*.fd' -print -quit)"
test -n "$code" || { echo "OVMF_CODE firmware image not found" >&2; exit 1; }
vars="${code/CODE/VARS}"
test -s "$vars" || { echo "matching OVMF variable store not found for $code" >&2; exit 1; }
cp "$vars" "$WORK/OVMF_VARS.fd"
boot_one UEFI "$WORK/uefi-serial.log" \
  -drive "if=pflash,format=raw,readonly=on,file=$code" \
  -drive "if=pflash,format=raw,file=$WORK/OVMF_VARS.fd"
echo "PASS: Debian-hosted Linux live ISO reached Linux/live userspace under BIOS and UEFI QEMU."
