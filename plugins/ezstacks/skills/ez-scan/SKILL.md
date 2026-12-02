---
name: ez-scan
description: Whole-repo health audit. Ranks the top problems by damage and ease of fixing (bugs and risk first, then bloat to delete or replace with stdlib/native) and ends with one "fix this first" verdict. Use for /ez-scan, "audit this codebase", "what can I delete", "find bloat", "where is the worst code". Report only, changes nothing.
argument-hint: "[path]"
---

# audit

Like `ezstacks:ez-attack`, but for the whole codebase, not a diff. The output is a short ranked list, not an inventory.

## Steps

1. **Map.** List the top-level structure, entry points, dependencies (manifest files), and size per directory (`git ls-files | xargs wc -l`, or `tokei` if installed). Use `Explore` agents for large repos, one per top-level area.
2. **Hunt** in each area for:
   - **Risk:** code with no check on money, auth, parsing, or concurrency; swallowed errors; secrets in source.
   - **Delete:** dead code, unused exports and deps, commented-out blocks, features with no caller.
   - **Replace:** hand-rolled stdlib/native equivalents, dependencies used for one function.
   - **Collapse:** abstractions with one implementation, pass-through layers, config for constants.
   - **Debt:** `shortcut:` comments whose limit has been reached (see `ezstacks:ez-ledger`).
3. **Confirm** each candidate with a grep or a run. "Unused" means you searched for callers and found none.
4. **Rank** by damage × ease. A risk outranks bloat at the same ease.

## Report

```
| # | Kind    | Where            | Problem                         | Fix                       | Lines saved |
|---|---------|------------------|---------------------------------|---------------------------|-------------|
| 1 | Risk    | src/pay/refund.ts| refund amount never re-checked  | validate against order    | 0           |
| 2 | Delete  | src/legacy/      | no imports since 2025           | remove dir                | 1,240       |
```

At most 10 rows. End with: `Fix first: #<n>, <one-line why>.`
