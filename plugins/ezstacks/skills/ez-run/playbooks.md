# Playbooks

Each step ends with its exit condition after the arrow. Copy steps verbatim into the todo list.

## Investigate

1. Restate the question as one sentence that has a checkable answer → the question is written down.
2. Find the entry point and trace the real flow, delegating wide searches to `Explore` → every hop has a file:line.
3. Confirm the key claim by running something (a script, a log, a test, a REPL) → at least one claim is observed, not inferred.
4. Answer with the trace and evidence; change no files → answer written, `git status` is clean.

## Bug

1. Reproduce it on the same surface the user hit (same command, page, or input) → you have seen it fail.
2. Find every caller of the code you suspect → caller list written.
3. Narrow to the root cause with evidence (bisect, logging, minimal input), not by reading alone → cause pinned to file:line, and you can explain why it fails.
4. Fix it once, where all callers route through. Climb the ladder for the fix itself → smallest diff at the root.
5. Leave a check that fails before the fix and passes after → check committed with the fix.
6. Re-run the original repro on the same surface → you have seen it pass.
7. Revert anything that only "might help" → diff contains only the fix and its check.
8. `ezstacks:ez-attack` on the diff → no proven Break findings remain.

## Feature

1. Write the done check as an observable behavior → one sentence that passes or fails.
2. Climb the ladder for the whole feature. Is it already here, in the stdlib, or native? → chosen rung named.
3. If it crosses a boundary or adds a public signature, run `ezstacks:ez-shape` → call sites and types settled.
4. Build the thinnest path that satisfies the done check end to end → it runs.
5. Add one check for each piece of risky logic → checks pass.
6. `ezstacks:ez-verify` against the done check → evidence captured.
7. `ezstacks:ez-attack` on the diff → no proven Break findings; Cut findings applied or justified.

## Refactor

1. Pin current behavior with a check you can run before and after (existing tests, a golden output, a script) → baseline captured and passing.
2. Remove dead code and redundant layers first → the base is smaller.
3. Make the structural change. Migrate every caller and delete the old path in the same change; no compatibility shims → one way to do it remains.
4. Re-run the baseline → identical result.
5. `ezstacks:ez-attack` (Cut lens matters most here) → done.

## Perf

1. Measure the current number on a realistic input, at least 3 runs → baseline with spread.
2. Explain the number: find what limits it (CPU, I/O, allocation, lock, network) with a profiler or timing, not a guess → the limiter is named with evidence.
3. Change only what the limiter points at, the smallest change that moves it → one targeted diff.
4. Re-measure the same way → before and after, same input, same runs.
5. Check that correctness still holds and that the work still happens (a faster no-op is not a win) → checks pass, output identical.
6. Report the two numbers, the limiter, and the spread → done.
