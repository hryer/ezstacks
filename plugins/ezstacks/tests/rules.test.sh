#!/bin/sh
# The 24 rules in hooks/rules.md and skills/ez-rules/SKILL.md must stay in step. Run: sh tests/rules.test.sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
short=$(sed -n '/^## The 24 rules/,/^## Never cut/s/^\([0-9][0-9]*\)\. \([^:]*\):.*/\1 \2/p' "$here/hooks/rules.md")
full=$(sed -n 's/^### \([0-9][0-9]*\)\. \(.*\)/\1 \2/p' "$here/skills/ez-rules/SKILL.md" | sed 's/ (the ladder)//')
fail() { echo "FAIL: $1" >&2; printf 'rules.md:\n%s\nez-rules:\n%s\n' "$short" "$full" >&2; exit 1; }
[ "$(printf '%s\n' "$short" | wc -l | tr -d ' ')" = 24 ] || fail "rules.md does not have 24 rules"
[ "$short" = "$full" ] || fail "rule numbers or names differ"
echo "ok: 24 rules match"
