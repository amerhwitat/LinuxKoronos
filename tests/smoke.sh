#!/usr/bin/env bash
set -euo pipefail
bin="${1:-./build/koronos-host}"
test -x "$bin"
help="$("$bin" --help)"
grep -q 'netdiag' <<<"$help"
grep -q 'web-search' <<<"$help"
grep -q 'network-settings' <<<"$help"
grep -q 'vpn-settings' <<<"$help"
info="$("$bin" info)"
grep -q '^kernel=Linux ' <<<"$info"
grep -q '^execution=unprivileged-linux-process$' <<<"$info"
profile="$("$bin" profile)"
grep -q '^profile=linux-hosted-v1$' <<<"$profile"
grep -q '^bare_metal_kernel=false$' <<<"$profile"
out="$("$bin" run -- /usr/bin/printf 'host-bridge-ok\n')"
printf 'process-adapter-output=%q\n' "$out"
[[ "$out" == "host-bridge-ok" ]]
set +e
"$bin" run -- /usr/bin/false
rc=$?
set -e
[[ "$rc" -eq 1 ]]
set +e
"$bin" run -- /definitely/not/a/koronos-command
rc=$?
set -e
[[ "$rc" -eq 127 ]]
# The desktop integration must forward URI arguments through the host adapter
# without invoking a shell or altering the argument boundaries.
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/voiceconnect" <<'EOF'
#!/usr/bin/env bash
printf 'voiceconnect-arg=<%s>\n' "$@"
EOF
chmod +x "$tmp/voiceconnect"
out="$(PATH="$tmp:$PATH" "$bin" voiceconnect 'voiceconnect-p2p://peer/test' '--flag with spaces')"
grep -q 'voiceconnect-arg=<voiceconnect-p2p://peer/test>' <<<"$out"
grep -q 'voiceconnect-arg=<--flag with spaces>' <<<"$out"

# Desktop profile launcher is a guarded Linux-hosted process adapter, not a
# Koronos-native session claim. Exercise both plan-only and explicit launch.
desktop_plan="$("$bin" desktop --profile marine --plan)"
grep -Fq "profile=marine" <<<"$desktop_plan"
grep -Fq "provider=octavian-desktop-shell" <<<"$desktop_plan"
grep -Fq "execution=linux-hosted-process" <<<"$desktop_plan"
grep -Fq "koronos_native_claim=false" <<<"$desktop_plan"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin"
cat > "$tmp/bin/octavian-desktop-shell" <<'SH'
#!/bin/sh
printf 'desktop-provider-argument=%s\n' "$1"
SH
chmod +x "$tmp/bin/octavian-desktop-shell"
launched="$(PATH="$tmp/bin:$PATH" "$bin" desktop --profile freexp --launch)"
grep -Fq "desktop-provider-argument=--desktop=freexp" <<<"$launched"
echo "LinuxKoronos hosted runtime smoke tests passed"
