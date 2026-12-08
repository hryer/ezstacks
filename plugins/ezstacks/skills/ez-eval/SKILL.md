---
name: ez-eval
description: Prove an LLM, prompt or agent change with an eval instead of one lucky run. Builds a small task set (should-act and should-not-act cases), runs k trials each, grades the outcome with code first and a calibrated LLM judge only when needed, and reports pass^k with a confidence interval. Use for /ez-eval, "eval this agent", "did the prompt change help", "is this agent reliable", or any change whose output is non-deterministic.
argument-hint: "<agent or prompt> [k=5]"
---

# ez-eval

One run of a model proves nothing: the next run can differ. An eval runs the same task many times and grades what actually happened.

```
task set ──► run k trials each ──► grade outcome ──► pass^k + CI ──► read transcripts
 (both sides)   (clean env each)    (code > LLM > human)   (stats.py)      (do failures look fair?)
```

## Words

- **Task**: one input with a done check. **Trial**: one attempt at it.
- **Transcript**: everything the agent did in a trial. **Outcome**: the end state you can read back (the row in the DB, the file, the tx on chain). Grade the outcome, not what the agent says it did.
- **Capability suite**: starts at a low pass rate; something to climb. **Regression suite**: sits near 100%; a drop is a bug. A capability task that holds near 100% graduates to regression.

## 1. Build the task set

- Start with 20–50 tasks taken from real failures and the checks you already run by hand. Not hundreds.
- Each task is unambiguous: two experts would give the same verdict. Write a reference solution or a reference outcome.
- Test both sides: cases where the agent **should** act and cases where it **should not** (should refuse, ask, or stop). One-sided sets train one-sided agents.
- Multi-step agents get multi-turn tasks: a fixed opening, a scripted or simulated user, and the whole conversation graded. One bad turn fails the task.
- Store tasks as data (`evals/<suite>/tasks.jsonl`), not inside the prompt being tested.

## 2. Run k trials

- k = 5 by default. More for money, custody or anything irreversible.
- Every trial starts from a clean environment: fresh DB, fresh testnet wallet, no state shared with another trial. Shared state makes failures correlate and the rate lie.
- Shuffle what shouldn't matter (option order, names, IDs) so the agent can't pass on a shortcut.
- Record each trial as one JSONL line: `{"task": "...", "trial": 1, "pass": true}`. Keep the transcript beside it.

## 3. Grade

Climb the ladder, stop at the first rung that holds:

| Rung | Use when | Watch for |
|---|---|---|
| **Code** | The outcome can be read back: a value, a status, a file, a tool call made or not made | Brittle string matching; grade state, not wording |
| **LLM judge** | The output is prose or judgment | Calibrate first (below) |
| **Human** | Calibrating the judge; spot-checking | Slow; use it on samples, not everything |

Grade outcomes, not the exact path: a different valid route still passes. Multi-part tasks can give partial credit, but the headline number is pass/fail.

**Calibrating an LLM judge**
- One judge per question, with a yes/no rubric that says what does **not** count.
- Give it an `unknown` verdict. Count unknowns separately; never score them as pass or fail.
- Use a different model from the one being tested when you can.
- Label 20–30 trials by hand. If the judge disagrees with you on more than a few, fix the rubric before you trust any number.
- Try to hack it: a long confident wrong answer, the right answer in the wrong place. If it passes, the judge is broken.

## 4. Report the number

Run `python3 stats.py results.jsonl --k 5` (in this skill's folder). It prints, per task and overall:

- **pass rate** with a 95% confidence interval.
- **pass@k**: at least one of k succeeds. Fine when a human picks the best of several tries.
- **pass^k**: all k succeed. Use this for anything a user or a ledger depends on. At 75% per trial, pass^3 is about 42%.

Before reading results, write down which number would change your decision (rule 21). Two runs whose intervals overlap are not different. A task at 0% across all trials is usually a broken task, not a weak agent: read it before blaming the model.

## 5. Read transcripts

Open at least three failing transcripts and one passing one.
- A failure should look fair: the agent really got it wrong. If it was the grader or the environment, fix that first.
- A pass should look earned, not a lucky guess or a grader loophole.
- When the score and what you see disagree, believe what you see and fix the eval.

## Keep it alive

- Every production failure becomes a task (rule 22).
- When a suite saturates (everything passes), add harder tasks or move it to regression.
- Re-run the regression suite on every prompt, model, or tool change. CI if it's cheap enough.

## Report

```
Eval: <suite>, N tasks × k trials, grader <code | judge (agreement X/Y with human)>
pass rate  0.84  [0.78, 0.89]
pass^5     0.61
failures   <task>: <what went wrong, from the transcript>
next       <the one fix the transcripts point to>
```
