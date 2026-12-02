#!/bin/sh
# Prints the ezstacks rules as hidden context.
#   $1 = session  -> plain text (SessionStart reads stdout as context)
#   $1 = subagent -> JSON (SubagentStart needs hookSpecificOutput)
# Level: $EZSTACKS_LEVEL, else <config>/ezstacks/level, else full.
set -eu

root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
file="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/ezstacks/level"
level=${EZSTACKS_LEVEL:-$(cat "$file" 2>/dev/null || true)}

case "$level" in
  off)   exit 0 ;;
  lite)  note="lite: the ladder is advice, skip it for throwaway work. Understand and Prove still apply." ;;
  ultra) note="ultra: question the requirement itself before the code. Deletion beats addition. Every new line must earn its place." ;;
  *)     level=full; note="full: the ladder is enforced, shortest correct diff, every change proven." ;;
esac

text=$(printf 'EZSTACKS ACTIVE (level %s)\n\n%s\n\nLevel %s' "$level" "$(cat "$root/hooks/rules.md")" "$note")

if [ "${1:-session}" = subagent ]; then
  printf '%s\n' "$text" | awk '
    BEGIN { ORS = ""; print "{\"hookSpecificOutput\":{\"hookEventName\":\"SubagentStart\",\"additionalContext\":\"" }
    { gsub(/\\/, "\\\\"); gsub(/"/, "\\\""); gsub(/\t/, "\\t"); if (NR > 1) print "\\n"; print }
    END { print "\"}}\n" }'
else
  printf '%s\n' "$text"
fi
