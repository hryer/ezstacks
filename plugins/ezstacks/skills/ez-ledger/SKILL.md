---
name: ez-ledger
description: Collect every `shortcut:` comment in the codebase into a debt ledger, so the deliberate corners ezstacks cut stay tracked instead of becoming "later means never". Flags shortcuts whose limit has been reached. Use for /ez-ledger, "list the shortcuts", "what did we defer", "debt ledger". Report only.
---

# debt

ezstacks marks every deliberate corner cut with `shortcut: <limit>, <upgrade>`. This skill turns those comments into a ledger.

## Steps

1. Find them: `rg -n "shortcut:" --glob '!node_modules' --glob '!.git'`. Fall back to `grep -rn` if `rg` is missing.
2. For each hit, split the comment into **limit** (what breaks, and when) and **upgrade** (what to do then).
3. Check whether the limit has been reached where you can do it cheaply: data size, call count, a TODO date, an issue that now exists. Mark **due**, **ok**, or **unknown**.
4. Flag comments that name no limit or no upgrade as **vague**. They are debt about debt.

## Report

```
| Where             | Limit                        | Upgrade              | Status  |
|-------------------|------------------------------|----------------------|---------|
| src/streak.ts:12  | recomputes on every read     | cache if p95 > 50ms  | unknown |
| api/lock.go:30    | global lock                  | per-account locks    | due     |
```

End with a count line: `N shortcuts: X due, Y ok, Z unknown, W vague.`
