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
# Record the real ISO directory tree. Do not assume live-build's directory
# capitalization/layout: variants legitimately place EFI/ISOLINUX assets in
# different paths, and an assumed path must not mask a genuine boot failure.
xorriso -indev "$ISO" -find / -type f -exec lsdl >"$WORK/iso-files.txt" 2>&1
xorriso -indev "$ISO" -report_el_torito plain >"$WORK/el-torito.txt" 2>&1
echo "ISO boot catalog:"
cat "$WORK/el-torito.txt"
echo "Relevant ISO boot files:"
grep -Ei 'vmlinuz|initrd|isolinux|bootx64|grub.*efi|efi.*img' "$WORK/iso-files.txt" | head -n 80 || true
grep -qi 'El Torito' "$WORK/el-torito.txt" || { echo "ISO has no El Torito boot catalog" >&2; exit 1; }
grep -Eiq 'vmlinuz|linux' "$WORK/iso-files.txt" || { echo "ISO file listing contains no Linux kernel image" >&2; exit 1; }
grep -Eiq 'initrd|initramfs' "$WORK/iso-files.txt" || { echo "ISO file listing contains no initramfs" >&2; exit 1; }
# Confirm the actual ISO's ISOLINUX config autoboots with a serial console;
# a menu with "timeout 0" or no ttyS0 kernel argument cannot pass headless
# BIOS boot and would otherwise only surface as an empty serial log.
xorriso -osirrox on -indev "$ISO" \
  -extract /isolinux/isolinux.cfg "$WORK/isolinux.cfg" \
  -extract /isolinux/live.cfg "$WORK/live.cfg" >/dev/null 2>&1
grep -Fq 'timeout 50' "$WORK/isolinux.cfg" || { echo "ISO /isolinux/isolinux.cfg has no autoboot timeout" >&2; exit 1; }
grep -Fq 'console=ttyS0,115200n8' "$WORK/live.cfg" || { echo "ISO /isolinux/live.cfg has no serial console" >&2; exit 1; }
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
  if ! grep -Eiq 'Run /init as init process|Debian GNU/Linux|login:|Live system' "$log"; then
    echo "QEMU $firmware did not reach Linux/live userspace markers" >&2
    echo "Serial trace ($log):" >&2
    cat "$log" >&2 || true
    return 1
  fi
  grep -Ei 'Run /init as init process|Debian GNU/Linux|login:|Live system' "$log" | tail -n 12
  echo "Saved $firmware serial trace: $log"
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
