---
name: ez-strict
description: Switch how strictly ezstacks applies its "write less" ladder, either lite, full (default), ultra, or off, and persist it for new sessions. Use for /ez-strict, "ezstacks ultra", "be stricter about code size", "turn ezstacks off".
argument-hint: "lite | full | ultra | off"
disable-model-invocation: true
---

# level

| Level | Ladder | Understand + Prove |
|---|---|---|
| `lite` | Advice. Skip it for throwaway work. | Always |
| `full` | Enforced. Shortest correct diff. (default) | Always |
| `ultra` | Also question the requirement itself. Deletion beats addition. | Always |
| `off` | ezstacks rules are not injected into new sessions or subagents. | n/a |

## Steps

1. Read the requested level from the arguments. If it is missing or not one of the four, show the table and stop.
2. Persist it:
   ```sh
   d="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/ezstacks"; mkdir -p "$d" && printf '%s\n' "<level>" > "$d/level"
   ```
3. Apply it in this session from now on, since the session context still shows the old level. Confirm in one line: `ezstacks level: <level>`.

`EZSTACKS_LEVEL=<level>` in the environment overrides the saved level for that shell.
