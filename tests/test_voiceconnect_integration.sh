#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
bash -n tools/build-arabic-font-pack.sh
bash -n tools/package-linux.sh
bash -n packaging/voiceconnect/voiceconnect-p2p
grep -Fq 'PIN="6aacd40dbb2182d5b818b95ecf5717f611cbe2a1"' packaging/voiceconnect/voiceconnect-p2p
grep -Fq 'share/fonts/chimera-ar-en' tools/package-linux.sh
grep -Fq 'voiceconnect-p2p.desktop' tools/package-linux.sh
node -e 'const f=require("./config/fonts/free-fonts.json"); if(f.families.length!==39) process.exit(1); if(f.families.filter(x=>x.script==="Arabic").length!==24) process.exit(1);'
echo "LinuxKoronos VoiceConnect package and font integration: PASS"
