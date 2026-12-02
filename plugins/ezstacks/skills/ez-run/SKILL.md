---
name: ez-run
description: Rigorous task runner. Turns a goal into one of five playbooks (investigate, bug, feature, refactor, perf), runs it as a todo list, and finishes only with evidence from the real artifact. Use for /ez-run, "go deep on this", or any task that touches several files, involves a design choice, or is a bug or slowdown whose cause is unknown.
argument-hint: "<goal>. done means <check>. show me <proof>."
---

# ez-run

You run the ezstacks loop (Understand, Shape, Build, Prove, Report) through a playbook. The playbook keeps you from skipping steps, and the evidence rule keeps you from declaring early victory.

## 1. Pin the brief

Pull six things out of the request. Write them at the top of your first reply in this order:

| Field | Meaning | If missing |
|---|---|---|
| Goal | What is wrong, or what is wanted | Ask. This is the only blocking question. |
| Done check | Something that can pass or fail | Propose one and proceed |
| Proof | The evidence the user wants to see | Default: command and output |
| Known facts | Logs, ids, repro steps, suspects | None |
| Constraints | "repro first", "no behavior change", "no new deps" | None |
| Rules in play | The 2-5 of the 24 rules this task leans on, by number | Pick them yourself |

Treat the user's theory of the cause as a fact to check, not a plan to follow.

For Rules in play, load `ezstacks:ez-rules` and read the full text of the ones you picked. Each ends with a test, and the report answers those tests.

## 2. Pick the playbook

| The request is... | Playbook |
|---|---|
| A question; nothing should change | Investigate |
| Something worked and now doesn't, or gives the wrong result | Bug |
| New behavior | Feature |
| Same behavior, better structure | Refactor |
| Measured slowness or resource use | Perf |

Read that playbook's section in [playbooks.md](playbooks.md). If two fit, take the first match in the table. If none fit, use Feature and say so.

## 3. Load the todo list

Copy the playbook's steps into `TodoWrite` word for word. Add task-specific detail under a step, but never drop or merge steps. Mark each step done only when its exit condition holds.

## 4. Execute

- Each step follows the loop rules in the session context. When a step names a skill, invoke it (`ezstacks:ez-shape`, `ezstacks:ez-verify`, `ezstacks:ez-attack`).
- Delegate to protect the main context. Use `Explore` agents for wide reads and searches, and parallel `general-purpose` agents for independent slices. Give each a self-contained brief: goal, files, done check, "do not edit outside X". Keep their summaries in the thread, not their raw output.
- Never block on the user for reversible choices. Pick the sensible default and note it in the report.
- When two fixes built on the same premise fail, stop and test the premise directly before writing a third.

## 5. Report

```
Result:   <one line: what changed or what was found>
Cause:    <bug/perf only: the root cause, file:line>
Evidence: <the exact commands run and their output, trimmed to what proves the done check>
Rules:    <each rule in play and the answer to its test, one line each>
Skipped:  <at most 3 lines: what was left out, when to add it>
```

Nothing is "done" without the Evidence line. If you could not prove it, say "Unverified:" and name exactly what is missing.
