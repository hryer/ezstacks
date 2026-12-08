---
name: ez-verify
description: Verify a change on the real artifact before calling it done, and leave one check behind for risky logic. Picks the right surface (CLI, HTTP, UI, library, bug repro, perf number) and returns the evidence. Use for /ez-verify, "verify this", "does it actually work", or before reporting any task as done.
---

# prove

A claim of "done" needs something observed. Compiling, type-checking, or "looks right" are proxies. Use them as gates, never as proof.

## 1. Match the surface

Prove it where the user will meet it:

| Change | Proof |
|---|---|
| CLI / script | Run the real command with real-ish input; show stdout, stderr, exit code |
| HTTP API | `curl` the running server; show status and body |
| Web UI | Drive it (Playwright, the browser tool, or the dev server + a screenshot); show the state after the action |
| Library function | A short script that calls the public API the way a caller would |
| Bug fix | The original repro: failing before, passing after, same input |
| Perf | Before and after numbers, same input, ≥3 runs, with the limiter named |
| LLM / prompt / agent | One run proves nothing. Run k trials on a small task set and report pass^k: use `ezstacks:ez-eval` |
| Config / infra | Apply to a scratch environment or run the dry-run/plan; show the diff |

If the surface can't be reached here (no credentials, no device), say exactly which step is unverified and what would verify it. Don't swap in a proxy silently.

## 2. Leave one check

Logic that can break quietly leaves exactly one runnable check: a small test in the project's existing framework, or an `assert`-based self-check if there is none. It has to fail when the logic breaks, so confirm that by breaking the logic once. Trivial one-liners need no check. No fixtures or suites unless asked.

## 3. Evidence block

```
Evidence:
$ <command>
<trimmed output that shows the done check passing>
```

Paste output, don't describe it. Trim noise, but never trim the line that proves the claim.

## Not proof

"It compiles." "Tests pass" when no test covers the change. "Should work." The agent's own summary of a subagent's work without checking it. A screenshot of the wrong page. A benchmark of code that skipped the work.
