#!/usr/bin/env bash
set -euo pipefail
command -v fc-match >/dev/null
command -v pango-view >/dev/null
fc-match -f '%{family}\n' 'Noto Naskh Arabic:lang=ar' | grep -qi 'Noto Naskh Arabic'
fc-match -f '%{family}\n' 'Amiri:lang=ar' | grep -qi 'Amiri'
tmp="$(mktemp --suffix=.png)"
trap 'rm -f "$tmp"' EXIT
pango-view --no-display --output="$tmp" --font='Noto Naskh Arabic 24' \
  --text='مرحبا بالعالم 123 ABC — اختبار التشكيل والاتجاه من اليمين إلى اليسار'
test -s "$tmp"
file "$tmp" | grep -qi 'PNG image'
echo "Arabic font fallback + HarfBuzz/Pango BiDi shaping smoke test: PASS"
