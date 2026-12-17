#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
DOC="$ROOT/docs/FIRMWARE-BOOT-MAP.md"
README="$ROOT/README.md"
test -s "$DOC"
for token in 'INT 10h' '4F00h' '4F01h' '4F02h' '4F03h' 'EFI_GRAPHICS_OUTPUT_PROTOCOL' 'GetMemoryMap' 'ExitBootServices' '0x00-0x1F' '0x30-0x3F' '0x80' '0xF0' '1920x1080' '1600x900' '1440x900' '1280x1024' '1024x768' '800x600' 'does not call BIOS interrupts'; do
  grep -Fq "$token" "$DOC" || { echo "missing firmware-map contract: $token" >&2; exit 1; }
done
grep -Fq 'Linux remains the operating-system kernel' "$README"
grep -Fq 'does not claim bare-metal boot capability' "$README"
echo "LinuxKoronos firmware map and hosted-runtime boundary checks passed."
