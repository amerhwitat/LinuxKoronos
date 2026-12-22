#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
bash -n tools/build-arabic-font-pack.sh
bash -n tools/package-linux.sh
bash -n packaging/voiceconnect/voiceconnect-p2p
grep -Fq 'PIN="6957b067ef74c6b9807c8efb1222dedf1adcedae"' packaging/voiceconnect/voiceconnect-p2p
grep -Fq 'https://github.com/amerhwitat/VoiceConnect-P2P.git' packaging/voiceconnect/voiceconnect-p2p
grep -Fq 'git rev-parse HEAD' packaging/voiceconnect/voiceconnect-p2p
grep -Fq 'cmake --build "$APP_HOME/build"' packaging/voiceconnect/voiceconnect-p2p
grep -Fq 'ctest --test-dir "$APP_HOME/build"' packaging/voiceconnect/voiceconnect-p2p
if grep -Eq 'amerhwitat/test|npm (ci|install)|node_modules/electron' packaging/voiceconnect/voiceconnect-p2p; then
  echo "VoiceConnect bootstrap references the obsolete Electron/test repository." >&2
  exit 1
fi
grep -Fq 'share/fonts/chimera-ar-en' tools/package-linux.sh
grep -Fq 'voiceconnect-p2p.desktop' tools/package-linux.sh
node -e 'const f=require("./config/fonts/free-fonts.json"); if(f.families.length!==39) process.exit(1); if(f.families.filter(x=>x.script==="Arabic").length!==24) process.exit(1);'
echo "LinuxKoronos VoiceConnect package and font integration: PASS"
