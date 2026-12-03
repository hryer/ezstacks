#!/bin/sh
# reports/render.sh turns the template into a PDF and rejects a broken diagram. Run: sh tests/report.test.sh
# Skips when the machine has no Chrome-family browser or no network.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
dir=$here/skills/reports
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $1" >&2; exit 1; }

code=0; out=$(sh "$dir/render.sh" "$dir/template.html" "$tmp/ok.pdf" 2>&1) || code=$?
[ "$code" != 3 ] || { echo "skip: no browser"; exit 0; }
case "$out" in *"did not load"*) echo "skip: no network"; exit 0 ;; esac
[ "$code" = 0 ] || fail "template did not render: $out"
[ "$(head -c 4 "$tmp/ok.pdf")" = "%PDF" ] || fail "output is not a PDF"

sed 's/B -- no --> D\[Show sign-in\]/B -- no --> D[Show sign-in/' "$dir/template.html" > "$tmp/broken.html"
if out=$(sh "$dir/render.sh" "$tmp/broken.html" "$tmp/broken.pdf" 2>&1); then fail "a broken diagram was accepted"; fi
case "$out" in *"diagram 1"*) ;; *) fail "the error does not name the diagram: $out" ;; esac
[ ! -e "$tmp/broken.pdf" ] || fail "a PDF was written for a broken report"
echo "ok: 5 checks"
