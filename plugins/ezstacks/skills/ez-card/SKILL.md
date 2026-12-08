---
name: ez-card
description: Quick reference card for ezstacks, covering how to use it, the loop, the ladder, the 25 rules, every skill, and the levels. Use for /ez-card within ezstacks, "ezstacks help", "what ezstacks commands are there".
disable-model-invocation: true
---

Print this card as-is, then answer any question the user added.

```
ezstacks: go deep, write less, prove it

HOW TO USE
  Nothing to remember. Ask for work the normal way: the loop, the ladder and the
  25 rules are already loaded in every session and every subagent.
  Three commands are worth knowing:
    /ezstacks:ez-run <goal>. done means <check>.   a big or unclear task
    /ezstacks:ez-attack                            before you merge
    /ezstacks:ez-secure                            anything security

LOOP    Understand → Shape (ladder) → Build → Prove → Report
LADDER  need it? → already in repo? → stdlib? → native? → installed dep?
        → write a small function → new package (last resort)

RULES   Understand   1 root cause   2 test the premise   3 redesign, don't bolt on
        Shape        4 laziness   5 subtract first   6 data shape first   7 model the domain
                     8 types   9 boundaries   10 reader load   11 experience first   12 compare designs
        Build        13 idempotent   14 separate, then lock   15 migrate and delete
                     16 end state   17 verifiable steps   18 build the lever
        Prove        19 prove it   20 test behavior   21 explain the number   22 encode lessons
        Work         23 don't block   24 guard context   25 conventional commits (must)

/ezstacks:ez-rules [number | topic]           the 25 rules in full, each with its test
/ezstacks:ez-run <goal>. done means <check>.  rigorous runner: investigate | bug | feature | refactor | perf
/ezstacks:ez-shape                            call sites → types → placement, before logic
/ezstacks:ez-verify                           verify on the real artifact, leave one check
/ezstacks:ez-attack [target]                  Break (proven failures) + Rules (25) + Cut (what to delete)
/ezstacks:ez-scan [path]                      whole repo, top 10, "fix this first"
/ezstacks:ez-ledger                           ledger of `shortcut:` comments
/ezstacks:ez-secure [area | full audit]       security: guidance, or the 6-phase audit
/ezstacks:ez-eval <agent | prompt> [k=5]     LLM/agent eval: k trials, graded outcome, pass^k + CI
/ezstacks:reports <what> [for <reader>]       PDF report: diagrams first, plain words, little text
/ezstacks:ez-strict lite|full|ultra|off       strictness of the ladder
```
