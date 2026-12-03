---
name: ez-rules
description: The 25 ezstacks rules in full, each with what to do and a test that tells you whether you followed it. Load it when a rule from the session rules applies and its one-line version is not enough (designing, debugging, refactoring, measuring, writing tests, working in parallel), when reviewing a change against the rules, or when the user asks what the rules are or why you made a choice. Use for /ez-rules.
argument-hint: "[rule number or topic]"
---

# The 25 rules

If the user gave a number or topic, show only the matching rules. Otherwise use this as the reference while you work: find the rules the task touches, and apply their tests.

When two rules pull apart, the depth rules (1-3, 6-12) decide **what** to build, and the ladder (4) decides **how little** code builds it.

## Understand

### 1. Root cause
Fix the fault, not the place it showed up. The root cause is the first point where the code did something it shouldn't, or failed to handle a state it should.
- Reproduce first. Keep asking "why" until the answer is a wrong decision in the code. When stuck, add logging and read the real state instead of guessing.
- Ask whether the state that triggered the symptom is allowed to exist. If yes, handle it where the code broke. If no, find what produced it. A guard, retry, swallowed error or clamped value there only hides the bug.
- Fix it once, in the place every caller routes through, and look for the same fault elsewhere.

**Test:** would the bug come back through a different caller? Then you fixed a symptom.

### 2. Test the premise
When two fixes built on the same assumption have failed the same check, the assumption is the suspect.
- Write it down: the one sentence both fixes took for granted.
- Find an observation that would look different if the sentence were false, and make that observation.
- Only then write the next fix.

**Test:** can you state the premise and show the evidence for it?

### 3. Redesign, don't bolt on
A new requirement changes the design. Ask what you would have built if it had been known from the start, and move the code toward that.
- Read every file the requirement affects before deciding.
- Carry the change through everything that refers to the old design: types, docs, examples.
- Plan the whole redesign, then deliver it in small steps (rule 17).

**Test:** does the new code read like part of the original design, or like a special case attached to it?

## Shape

### 4. Laziness (the ladder)
Write the least code that solves the problem. Stop at the first rung that holds:
1. Does it need to exist?
2. Is it already in this codebase? Search first, then reuse or extend. Never a second copy.
3. Standard library?
4. Native platform feature?
5. An installed dependency?
6. A small function of your own?
7. Only then a new package, with the reason stated. Crypto, auth and parsers of untrusted formats are the exception: use a vetted library.

Also: make each decision in one place and pass the result along, instead of re-deciding it in several places.

**Test:** did you search the repo before writing? Could a reviewer delete any line and still pass the done check?

### 5. Subtract first
Remove before you add. Delete dead code, unused options, redundant validators and stubs, then build on the simpler base.
- Design for how the code is actually used, not for edge cases nobody has hit.
- A file or reference with nothing new in it gets deleted, not left as a stub.

**Test:** is the system simpler than you found it, behind the same or a smaller surface?

### 6. Data shape first
Get the data right and the logic becomes obvious. Define the core types early, list every way the data is read and written, and pick structures that fit the common paths.
- Do shared groundwork first (types, a test harness, CI), because it helps every later step.
- Before two actors share state, ask what happens if the other one changes it mid-way. If the answer isn't "nothing", separate them (rule 14).

**Test:** can you describe the main data structure and its access patterns before writing any function body?

### 7. Model the domain
Put the domain into a data structure instead of spreading it across conditionals.
- A state machine instead of several booleans or phase checks.
- A map, registry or tagged union instead of the same `if` in several files.
- A typed model instead of loose parameters.

Don't force it. Plain code is right when the shape is small, local and unlikely to grow.

**Test:** did this feature add one more branch to an if/else chain, or a second flag that must agree with the first? Then the model is missing.

### 8. Types
Let the compiler reject what should never happen.
- Illegal states can't be written: one union, not two booleans that allow four combinations.
- Two values with the same primitive type but different meanings (user id and order id) get separate types, checked once when created.
- Handle every variant, and make a new variant a compile error until it is handled.
- Data from outside has no type until a parse function gives it one. When a schema owns a shape, derive the type from the schema.

**Test:** can a caller pass arguments in the wrong order, or build an impossible value, without an error?

### 9. Boundaries
Validate, parse and handle errors where data crosses into the system: CLI args, config, network, external APIs. Inside, trust the types.
- No re-validation and no repeated null checks in inner code.
- Keep framework and transport types out of the core. Business logic is pure functions, and the shell that calls them is thin.

**Test:** is this data crossing a boundary right now? If not, the check is redundant. Could this logic be a pure function the shell just calls?

### 10. Reader load
Count what a reader must do to understand the code: layers to trace, and state to keep in their head. Cut both.
- Inline anything that only forwards: a wrapper with one caller, an adapter with one implementation.
- Shrink state: a return value over a mutation, a local over a field, a field over a global. Compute it instead of keeping a copy in sync.

**Test:** can a new reader answer "where does X come from?" and "what can change X?" in 30 seconds?

### 11. Experience first
When your convenience and the user's experience conflict, the user wins. The user is whoever consumes the work: the end user of a UI, the developer calling an API, the person who maintains this next.
- Every feature, option and control must justify itself. Three finished features beat ten rough ones.
- Finish the details: error messages, empty states, feedback, alignment.

**Test:** did you pick this because it is better to use, or because it was easier to build?

### 12. Compare designs
For a decision with no precedent in the codebase (a new interaction, a new architecture), don't commit to the first idea. Sketch two or three options cheaply and compare them side by side: call sites, a throwaway page, a short script.

Skip this when the codebase already has a pattern for it. Follow the pattern.

**Test:** can you name the option you rejected and why?

## Build

### 13. Idempotent
Every step that changes state must reach the same correct result however many times it runs and wherever the last run died.
- Read the current state, compare it to the goal, apply only the difference. Never rely on what the previous run meant to do.
- Leftovers (a lock, a temp file, a half-written record) must be recognizable as stale. Write to a temp path and rename into place.

**Test:** what happens if this runs twice? What if it crashed after each line?

### 14. Separate, then lock
When concurrent actors might write the same file, key, branch or object, first ask whether they need to share it at all. Give each its own file, key or directory, and merge only where the state is read.

Lock (a lockfile, one writer, compare-and-swap) only when a single shared target is a real requirement. Telling agents or threads to "be careful" is not concurrency control.

**Test:** can two of these run at the same moment without either seeing the other's writes?

### 15. Migrate and delete
When a new internal API replaces an old one, move every caller and delete the old API in the same change. No compatibility layer "for now".
- Update tests to assert the new contract, and delete tests that only protected the old internals.

Applies when no outside user depends on the old API. A public API keeps its deprecation path.

**Test:** after your change, does `grep` still find the old name?

### 16. End state
In a planned rewrite or migration, aim at the target design. Don't write throwaway code to keep every intermediate step smooth, because that code tends to stay.
- Say up front where temporary breakage is acceptable, keep it scoped and reversible.
- Keep checks running on the areas you're touching, and run the full verification at the end.

**Test:** is there code in the diff that exists only to bridge two steps of your own plan?

### 17. Verifiable steps
Break the work into small units that each end in a state you can check. Don't start the next one until the current one is green.
- In a sweep: known-good state, one change, run the check, continue.
- Deliver in the order that proves the work: failing test before the fix, deletion before the reshape, baseline before the optimization.

**Test:** if step 6 fails, do you know that steps 1-5 were fine?

### 18. Build the lever
When the work isn't trivial (a migration, a sweep of similar edits, an analysis, a repeated check), write the tool that does it: a script, a codemod, a generator. Then a reviewer can rerun it.
- Do the first unit by hand, write the tool, and prove it by rerunning it on that unit. Make it safe to rerun (rule 13).
- The smallest script that does the job. Never a framework.

Skip it for a couple of obvious edits.

**Test:** could someone else reproduce your result by running one command?

## Prove

### 19. Prove it
Check the real thing directly: run the feature, read the actual value, look at the diff. File timestamps, cached output, a subagent's "done" and "it compiles" are proxies.
- When a check fails, suspect how you observed it before you suspect the system.
- Script the check when you can, so it can be rerun.

**Test:** did you see the result yourself, on the same surface the user will use?

### 20. Test behavior
A test asserts what callers can observe through the interface: return values, errors, state they can read back, what an outside service receives. Private helpers and internal call order are not behavior.

Judge every test with two imagined edits:
- Break the behavior. If the test still passes, it proves nothing.
- Change the internals, keep the results. If the test fails, it is pinned to the implementation.

Take the expected value from the requirement, never from the code under test.

**Test:** does the check fail when you break the logic on purpose?

### 21. Explain the number
Before you trust or report a measurement (a speedup, a latency, an eval score):
- Write down beforehand which result would change your decision, and how much the number moves between identical runs.
- Name what limits it, from a profile or counters, not from reading the code. Ask "why isn't it double?"
- List what else it could be measuring (errors, cached or skipped work, code that never ran, noise) and rule each out.
- Report the run count and spread with the number.

**Test:** can you say why the number is what it is, and not just what it is?

### 22. Encode lessons
When you make the same mistake twice, or write the same instruction twice, turn it into structure: a lint rule, a type, a test, a runtime check, a script. If structure can enforce it, don't also keep the written note.

If it truly needs judgment, make the instruction prominent and add an example of the failure.

**Test:** what stops this mistake next time, other than someone remembering?

## Work

### 23. Don't block
The user reviews after the fact. For anything reversible (code, notes, task order), pick the sensible default, do it, and say what you chose and why.

Stop and ask only before something irreversible: a force-push, deleting data, sending a message to someone outside. Product direction is the user's call. Execution is yours.

**Test:** is the thing you're about to ask about undoable? Then do it and report it.

### 24. Guard context
A full context window makes reasoning worse. Send wide reads, long logs and big searches to subagents, and keep their summaries, not their raw output. Don't re-read files you already have.

**Test:** is the bulky output going to be needed again verbatim? If not, it shouldn't be in the main thread.

### 25. Conventional commits
Every commit message and every PR title must follow Conventional Commits. This one is not optional.

```
type(scope): summary

body: why the change was needed, when the summary is not enough

BREAKING CHANGE: what breaks and what to do instead
```

- `type` is one of: `feat` (new behavior), `fix` (bug fix), `docs`, `refactor` (same behavior, new structure), `perf`, `test`, `build`, `ci`, `chore`, `revert`.
- `scope` is optional: the module or area, in lowercase, e.g. `fix(export): ...`.
- `summary` is imperative, lowercase, under 72 characters, with no full stop: "add retry to webhook sender", not "Added retries."
- A breaking change puts `!` after the type or scope (`feat(api)!: ...`) and adds a `BREAKING CHANGE:` footer.
- One logical change per commit. If the summary needs "and", split the commit.

**Test:** could a changelog be built from `git log --oneline` alone, with every line starting with a valid type?
