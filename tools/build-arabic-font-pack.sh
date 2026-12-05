#!/usr/bin/env bash
set -euo pipefail
OUT="${1:-${FONT_OUT:-${TMPDIR:-/tmp}/linuxkoronos-fonts}}"
WORK="${FONT_WORK:-${TMPDIR:-/tmp}/google-fonts-koronos}"
REV="4662aa00aa3cbe69de11428b65ead922c2ab9683"
SOURCE="https://github.com/google/fonts.git"
if [[ ! -d "$WORK/.git" ]]; then
  rm -rf "$WORK"
  git clone --filter=blob:none --sparse --no-checkout "$SOURCE" "$WORK"
fi
git -C "$WORK" sparse-checkout set ofl/notosansarabic ofl/notonaskharabic ofl/amiri ofl/scheherazadenew ofl/notosans
git -C "$WORK" fetch --no-tags origin "$REV"
git -C "$WORK" checkout --detach "$REV"
rm -rf "$OUT"
mkdir -p "$OUT/fonts" "$OUT/licenses"
printf 'family\tfile\tlicense\tsource_revision\n' > "$OUT/font-manifest.tsv"
for family in notosansarabic notonaskharabic amiri scheherazadenew notosans; do
  source_dir="$WORK/ofl/$family"
  [[ -d "$source_dir" && -s "$source_dir/OFL.txt" ]] || { echo "Missing licensed font family: $family" >&2; exit 1; }
  count=0
  while IFS= read -r -d '' font; do
    install -m 0644 "$font" "$OUT/fonts/$(basename "$font")"
    printf '%s\t%s\tOFL-1.1\t%s\n' "$family" "$(basename "$font")" "$REV" >> "$OUT/font-manifest.tsv"
    count=$((count+1))
  done < <(find "$source_dir" -maxdepth 1 -type f \( -iname '*.ttf' -o -iname '*.otf' \) -print0)
  (( count > 0 )) || { echo "No font binaries found: $family" >&2; exit 1; }
  install -m 0644 "$source_dir/OFL.txt" "$OUT/licenses/$family-OFL.txt"
done
(cd "$OUT" && find fonts -type f -print0 | sort -z | xargs -0 sha256sum) > "$OUT/SHA256SUMS"
(( $(find "$OUT/fonts" -type f | wc -l) >= 10 )) || { echo "Insufficient font binaries" >&2; exit 1; }
echo "Pinned SIL OFL Arabic/Latin font pack: $OUT"
