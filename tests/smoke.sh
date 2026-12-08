#!/usr/bin/env bash
set -euo pipefail
bin="${1:-./build/koronos-host}"
test -x "$bin"
"$bin" --help >/dev/null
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
printf 'voiceconnect-arg=<%s>\\n' "$@"
EOF
chmod +x "$tmp/voiceconnect"
out="$(PATH="$tmp:$PATH" "$bin" voiceconnect 'voiceconnect-p2p://peer/test' '--flag with spaces')"
grep -q 'voiceconnect-arg=<voiceconnect-p2p://peer/test>' <<<"$out"
grep -q 'voiceconnect-arg=<--flag with spaces>' <<<"$out"
echo "LinuxKoronos hosted runtime smoke tests passed"
