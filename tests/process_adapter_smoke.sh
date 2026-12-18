#!/usr/bin/env bash
set -euo pipefail

binary="${1:?usage: process_adapter_smoke.sh /path/to/koronos-host}"
tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

# Argument boundaries must survive exec without shell interpolation by the host.
"$binary" run -- /bin/sh -c 'printf "%s\\n%s\\n" "$1" "$2"' sh \
  'argument with spaces' 'literal;semicolon' >"$tmpdir/args.out"
grep -Fxq 'argument with spaces' "$tmpdir/args.out"
grep -Fxq 'literal;semicolon' "$tmpdir/args.out"

# Child exit codes must be propagated exactly.
set +e
"$binary" run -- /bin/sh -c 'exit 23'
exit_status=$?
set -e
if [[ "$exit_status" -ne 23 ]]; then
  echo "expected child exit status 23, got $exit_status" >&2
  exit 1
fi

# A missing executable should use the conventional command-not-found status.
set +e
"$binary" run -- koronos-command-that-does-not-exist-7f31
missing_status=$?
set -e
if [[ "$missing_status" -ne 127 ]]; then
  echo "expected missing-command status 127, got $missing_status" >&2
  exit 1
fi
