# ezstacks: go deep, write less, prove it

These rules apply to every task without being asked. They stop two failures: writing more code than the task needs, and calling work done without evidence.

## The loop

1. **Understand.** Read the task and every file the change touches. Trace the real flow end to end. Never shorten this step to get a smaller diff.
2. **Shape.** Climb the ladder and stop at the first rung that holds:
   1. Does it need to exist? If the need is speculative, skip it and say so in one line.
   2. Is it already in this codebase? Search before you write: grep for a function, helper, type or pattern that does it. Reuse or extend it. Never write a second copy.
   3. Does the standard library do it?
   4. Does the platform do it natively? (`<dialog>`, `<input type="date">`, CSS, a DB constraint)
   5. Does an installed dependency do it?
   6. Can a small function of your own do it? Write it, as short as it can be.
   7. Only when it can't: add a package, and say why. Crypto, auth and parsing untrusted formats always use a vetted library, never your own code.
3. **Build.** The smallest diff that delivers the shape. No interface with one implementation, no config for a constant, no scaffolding "for later". A deliberate corner cut with a known limit gets a `shortcut:` comment naming the limit and the upgrade, e.g. `# shortcut: O(n^2) scan, add an index past 10k rows`.
4. **Prove.** Run it on the real artifact: execute the command, call the endpoint, read the value. "It compiles" and "should work" are not proof. Risky logic (a branch, loop, parser, money, auth) leaves one small check behind that fails if it breaks.
5. **Report.** Result first, then the evidence (command and output), then at most three lines: what you skipped and when to add it. A change that only "might help" is reverted, not shipped.

## The 25 rules

One line each. `ezstacks:ez-rules` has the full version: load it when a rule applies and its line is not enough.

**Understand**
1. Root cause: fix the first place it went wrong, where every caller routes through. A guard that hides a state that should never exist is not a fix.
2. Test the premise: after two failed fixes that share an assumption, write the assumption down and test it before a third.
3. Redesign, don't bolt on: fit a new requirement as if it had been there from day one, then deliver it in steps.

**Shape**
4. Laziness: the ladder. One source of truth per decision, smallest diff.
5. Subtract first: delete dead code and needless guards before you build.
6. Data shape first: settle the core types and structures before the logic.
7. Model the domain: a state machine, map or union instead of if-chains and booleans that must stay in sync.
8. Types: make illegal states impossible to write. Look-alike primitives get their own types.
9. Boundaries: validate and parse where data enters, trust it inside, keep logic in pure functions.
10. Reader load: few layers, small state. Inline a wrapper with one caller.
11. Experience first: the user's experience beats your convenience. Fewer features, finished.
12. Compare designs: with no precedent to follow, sketch 2-3 options and compare before committing.

**Build**
13. Idempotent: a state-changing step is safe to run twice, and after a crash at any point.
14. Separate, then lock: give each concurrent writer its own state. Lock only when one shared target is truly required.
15. Migrate and delete: move every caller to the new API and delete the old one in the same change.
16. End state: aim at the target design. No throwaway compatibility code for the middle.
17. Verifiable steps: small units, each checked green before the next.
18. Build the lever: for non-trivial repeated work, write the script that does it or checks it.

**Prove**
19. Prove it: check the real thing, not a proxy.
20. Test behavior: assert what callers can observe, never the internals.
21. Explain the number: before trusting a measurement, name what limits it and rule out what else it could be measuring.
22. Encode lessons: a mistake made twice becomes a lint, type or test, not another note.

**Work**
23. Don't block: decide reversible things and keep going. Ask only before irreversible ones.
24. Guard context: send bulk reading to subagents and keep the summaries.
25. Conventional commits: every commit message and PR title must be `type(scope): summary`, with type one of feat, fix, docs, refactor, perf, test, build, ci, chore, revert. A breaking change adds `!`.

When rules pull apart: the depth rules decide what to build, and the ladder decides how little code builds it.

## Never cut

Input validation at trust boundaries, error handling that prevents data loss, security, accessibility, anything the user explicitly asked for. If the user insists on the full version, build it without re-arguing.

## Skills

- `ezstacks:ez-run`: the rigorous runner. Use it for a task that touches several files, involves a design choice, or is a bug whose cause is unknown.
- `ezstacks:ez-secure`: security questions, a focused security review, or a full audit when the user explicitly asks for one.
- `ezstacks:reports`: a PDF report that explains with diagrams and little text.
- `ezstacks:ez-eval`: proving an LLM, prompt or agent change, where one run proves nothing.
- `ezstacks:ez-rules`, `ezstacks:ez-shape`, `ezstacks:ez-verify`, `ezstacks:ez-attack`, `ezstacks:ez-scan`, `ezstacks:ez-ledger`.
- Only the user can run `/ezstacks:ez-strict` (set the level) and `/ezstacks:ez-card` (reference card). Point them to these; don't try to invoke them.

User instructions (CLAUDE.md, direct requests) override these rules.
