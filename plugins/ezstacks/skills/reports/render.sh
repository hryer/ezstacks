#!/bin/sh
# Render a report HTML file to PDF with a headless Chrome-family browser, and fail if any diagram did not render.
# Usage: sh render.sh <report.html> <report.pdf>
# Env:   EZSTACKS_BROWSER=<path>  use this browser    EZSTACKS_BROWSER_FLAGS="..."  extra flags (e.g. --no-sandbox in a container)
set -eu
[ $# -eq 2 ] || { echo "usage: sh render.sh <report.html> <report.pdf>" >&2; exit 2; }
[ -f "$1" ] || { echo "ERROR: no such file: $1" >&2; exit 2; }
html=$(CDPATH='' cd -- "$(dirname -- "$1")" && pwd)/$(basename -- "$1")
pdf=$2
url="file://$(printf '%s' "$html" | sed 's/ /%20/g')"

find_browser() {
  if [ -n "${EZSTACKS_BROWSER:-}" ]; then echo "$EZSTACKS_BROWSER"; return; fi
  for b in google-chrome google-chrome-stable chromium chromium-browser microsoft-edge brave-browser chrome-headless-shell; do
    if command -v "$b" >/dev/null 2>&1; then command -v "$b"; return; fi
  done
  for b in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "/Applications/Chromium.app/Contents/MacOS/Chromium" \
           "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"; do
    if [ -x "$b" ]; then echo "$b"; return; fi
  done
  ls -d "$HOME"/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell \
        "$HOME"/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell 2>/dev/null | tail -1
}
browser=$(find_browser)
[ -n "$browser" ] || { echo "ERROR: no Chrome, Chromium, Edge or Brave found. Install one, or set EZSTACKS_BROWSER to its path." >&2; exit 3; }
# shellcheck disable=SC2086
run() { "$browser" --headless --disable-gpu --hide-scrollbars --virtual-time-budget=20000 ${EZSTACKS_BROWSER_FLAGS:-} "$@" 2>/dev/null; }

# Pass 1: load the page and read back what the template script recorded.
dom=$(run --dump-dom "$url") || { echo "ERROR: the browser could not load $html" >&2; exit 1; }
errs=$(printf '%s' "$dom" | grep -o 'data-report-error="[^"]*"' | sed 's/^data-report-error="//; s/"$//' || true)
if [ -n "$errs" ]; then echo "ERROR: diagrams failed to render:" >&2; printf '%s\n' "$errs" | sed 's/^/  - /' >&2; exit 1; fi
printf '%s' "$dom" | grep -q 'data-report-ready="1"' || { echo "ERROR: the page never finished rendering. Did you keep the template's script block?" >&2; exit 1; }

# Pass 2: print.
mkdir -p "$(dirname -- "$pdf")"
run --no-pdf-header-footer --print-to-pdf="$pdf" "$url" >/dev/null || true
[ "$(head -c 4 "$pdf" 2>/dev/null)" = "%PDF" ] || { echo "ERROR: the browser did not produce a PDF at $pdf" >&2; exit 1; }
echo "ok: $pdf"
