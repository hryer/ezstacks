---
name: ez-attack
description: Review a diff through three lenses at once. Break looks for bugs, broken callers, edge cases, security and data loss, and every finding needs a concrete failing case. Cut looks for over-engineering, and every finding needs its replacement. Rules checks the diff against the 25 ezstacks rules. Independent breaker agents attack the change, and only findings that survive stay. Use for /ez-attack, "review this", "is this over-engineered", "what can we delete", or before merging.
argument-hint: "[path | commit range | PR number]"
---

# ez-attack

The agent that wrote the code is the worst judge of it. Review with fresh agents, and keep only what holds up.

## 1. Scope

- An argument was given: that path, range, or PR (`gh pr diff <n>`).
- Otherwise: uncommitted changes plus the branch against its base (`git diff`, `git diff $(git merge-base HEAD main)...HEAD`).

Read the diff **and** the code it touches: every caller of a changed function and every reader of a changed type. Diff-only reviews miss the callers they break.

## 2. Three lenses, in parallel

**Break.** Spawn 1–3 `ezstacks:ez-breaker` agents. Use one per independent area for large diffs, or one for small ones. Give each the diff, the caller list, and the done check. Each finding must name a concrete input or sequence that fails.
Categories: wrong result, broken caller, unhandled edge (empty, null, huge, unicode, concurrent), security (injection, authz, secrets, unsafe deserialization), data loss, resource leak, missing check on risky logic.

**Cut.** Do this yourself while the breakers run. Each finding names what to delete and what replaces it.
Categories: reinvented stdlib, an avoidable new dependency, a hand-built version of a native feature, an abstraction with one user, dead flexibility (unused options, params, branches), a wrapper that only forwards, a comment explaining what the code already says.

**Rules.** Also yourself: check the diff against the 25 rules (`ezstacks:ez-rules`). Report a broken rule only when you can point at the line that breaks it and apply that rule's test. The usual ones in a diff: a second copy of something the repo already has (4), a symptom guard (1), an old API left beside its replacement (15), a test pinned to internals (20), a step that isn't safe to run twice (13), a commit message that isn't `type(scope): summary` (25).

## 3. Verify

For each Break finding, run the failing case when it can be run safely (a test, a script, a curl). Mark it **proven** if it fails as claimed, **unproven** if it can't be run here, and drop it if it doesn't fail. Never report a theoretical issue as proven.

## 4. Report

One line per finding, ordered: proven Break, then unproven Break, then Rule, then Cut.

```
[BREAK proven]   src/export.ts:88: last row dropped when count % 500 == 0. Repro: 1000-row fixture → 999 rows. Fix: `<=` in flush loop.
[BREAK unproven] api/auth.go:41: token compared with ==, timing leak. Needs: a timing harness. Fix: subtle.ConstantTimeCompare.
[RULE 4]         src/dates.ts:12-30: new formatDate() duplicates lib/format.ts:8 formatDay(). Fix: call formatDay.
[CUT]            lib/cache.ts:1-120: custom LRU class. Replace: Map + size check (8 lines), or the existing lru-cache dep.
```

End with one verdict line: `Ship`, `Ship after fixes: <ids>`, or `Rework: <why>`. Report only, and change no code unless the user asks for the fixes.
