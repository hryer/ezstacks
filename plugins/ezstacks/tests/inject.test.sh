#!/bin/sh
# Checks hooks/inject.sh level handling and subagent JSON. Run: sh tests/inject.test.sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
export CLAUDE_CONFIG_DIR="$tmp"; unset EZSTACKS_LEVEL || true
run() { sh "$here/hooks/inject.sh" "$@"; }
fail() { echo "FAIL: $1" >&2; exit 1; }

run session | grep -q 'level full' || fail "default is full"
mkdir -p "$tmp/ezstacks"; echo ultra > "$tmp/ezstacks/level"
run session | grep -q 'level ultra' || fail "saved level read"
EZSTACKS_LEVEL=lite run session | grep -q 'level lite' || fail "env overrides file"
echo bogus > "$tmp/ezstacks/level"
run session | grep -q 'level full' || fail "unknown level falls back to full"
echo off > "$tmp/ezstacks/level"
[ -z "$(run session)" ] || fail "off prints nothing"
[ -z "$(run subagent)" ] || fail "off prints nothing for subagents"
rm "$tmp/ezstacks/level"
run subagent | python3 -c 'import json,sys; d=json.load(sys.stdin)["hookSpecificOutput"]; assert d["hookEventName"]=="SubagentStart" and "Understand" in d["additionalContext"]' \
  || fail "subagent output is valid JSON with the rules"
echo "ok: 7 checks"
