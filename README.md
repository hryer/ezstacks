# ezstacks

**Go deep, write less, prove it.** One coding discipline for Claude Code, inspired by poteto's pstack (understand deeply, verify on the real artifact, never claim done without evidence), DietrichGebert's ponytail (write the least code that works), and Cloudflare's security-audit design (adversarial validation, three verdicts, a coverage ledger).

## Install

In Claude Code:

```text
/plugin marketplace add hryer/ezstacks
/plugin install ezstacks@ezstacks
```

Or from a terminal:

```sh
claude plugin marketplace add hryer/ezstacks
claude plugin install ezstacks@ezstacks
```

Restart Claude Code. A new session shows "Loading ezstacks", and the rules are in context. To update later: `claude plugin marketplace update ezstacks && claude plugin update ezstacks@ezstacks`.

Keep standalone `ponytail` / `pstack` plugins disabled; ezstacks replaces both.

Needs `sh` (hooks) and `python3` (the ez-secure validator). `reports` also needs Chrome, Chromium, Edge or Brave, and network access for the diagram library.

## What it does

You don't have to invoke anything. Every session and every subagent gets the loop, the ladder and the 25 rules automatically:

**Understand → Shape (the ladder) → Build → Prove → Report**

```mermaid
flowchart LR
  U[Understand] --> S[Shape<br/>climb the ladder] --> B[Build<br/>smallest diff] --> P{Prove}
  P -->|code| V[ez-verify<br/>run it for real]
  P -->|LLM / agent| E[ez-eval<br/>k trials, pass^k]
  V --> R[Report]
  E --> R
```

The ladder, stop at the first rung that holds: need it? → already in the repo (search, then reuse)? → stdlib? → native? → installed dependency? → write a small function → new package (last resort; crypto, auth and parsers of untrusted input always use a vetted library).

### The 25 rules

Rules 1 to 24 are inspired by pstack's principles. Rule 25, Conventional Commits, is a must for every commit message and PR title. One line each is always loaded; `/ezstacks:ez-rules` has the full text with a test per rule.

| | Rules |
|---|---|
| **Understand** | 1 root cause · 2 test the premise · 3 redesign, don't bolt on |
| **Shape** | 4 laziness (the ladder) · 5 subtract first · 6 data shape first · 7 model the domain · 8 types · 9 boundaries · 10 reader load · 11 experience first · 12 compare designs |
| **Build** | 13 idempotent · 14 separate, then lock · 15 migrate and delete · 16 end state · 17 verifiable steps · 18 build the lever |
| **Prove** | 19 prove it · 20 test behavior · 21 explain the number · 22 encode lessons |
| **Work** | 23 don't block · 24 guard context · 25 conventional commits |

### Skills

Three are worth remembering: `ez-run` for a big or unclear task, `ez-attack` before merging, `ez-secure` for security.

| Skill | Use |
|---|---|
| `/ezstacks:ez-run <goal>. done means <check>.` | Rigorous runner with 5 playbooks: investigate, bug, feature, refactor, perf; names the rules in play and answers their tests |
| `/ezstacks:ez-rules [number \| topic]` | The 25 rules in full, each with its test |
| `/ezstacks:ez-shape` | Call sites, then types, then placement, before logic |
| `/ezstacks:ez-verify` | Verify on the real surface; leave one check for risky logic |
| `/ezstacks:ez-attack [target]` | Break lens (proven failures, via `ez-breaker` agents) + Rules lens (the 25) + Cut lens (what to delete) |
| `/ezstacks:ez-scan [path]` | Whole repo, top 10 ranked, "fix this first" |
| `/ezstacks:ez-ledger` | Ledger of `shortcut:` comments |
| `/ezstacks:ez-secure [area \| full audit]` | Security guidance, or the 6-phase audit with disprovers; writes to `~/.ezstacks/security/<repo>/run-N/` |
| `/ezstacks:ez-eval <agent \| prompt> [k=5]` | Eval for non-deterministic work: two-sided task set, k trials each, outcome graded by code first (LLM judge only once calibrated), pass^k with a confidence interval |
| `/ezstacks:reports <what> [for <reader>]` | A PDF report that explains with flowcharts, sequence diagrams and trees, in plain words with little text. Writes to `reports/` |
| `/ezstacks:ez-strict lite\|full\|ultra\|off` | Strictness of the ladder (saved to `~/.claude/ezstacks/level`) |
| `/ezstacks:ez-card` | Reference card |

### How ez-eval works

Code is proven by running it once. A model is not: the next run can differ. `ez-eval` runs each task k times and grades what actually happened.

```mermaid
flowchart LR
  T[Task set<br/>should act + should not] --> K[k trials each<br/>clean env per trial]
  K --> G{Grade the outcome}
  G -->|readable state| C[Code check]
  G -->|prose / judgment| J[LLM judge<br/>calibrated vs human]
  C --> N[stats.py<br/>pass rate + CI, pass^k]
  J --> N
  N --> X[Read transcripts<br/>do failures look fair?]
  X -.->|new failure becomes a task| T
```

Which number to trust:

```mermaid
flowchart TD
  Q{Who depends on the result?}
  Q -->|a human picks the best try| A[pass@k<br/>at least one of k passes]
  Q -->|a user or a ledger, every time| H[pass^k<br/>all k pass]
  H --> Z[75% per trial: pass^3 is about 42%]
```

## Layout

```
plugins/ezstacks/
  hooks/hooks.json       SessionStart + SubagentStart → inject.sh
  hooks/inject.sh        prints rules.md at the saved level
  hooks/rules.md         the loop, the ladder, the 25 rules (one line each), the never-cut list
  skills/ez-*/           ez-rules (the 25 in full), ez-run (+ playbooks.md), ez-shape, ez-verify, ez-attack, ez-scan, ez-ledger, ez-strict, ez-card, ez-secure, ez-eval (+ stats.py)
  skills/reports/        SKILL.md, template.html, render.sh (HTML → PDF, fails on a broken diagram)
  agents/ez-breaker.md   fresh-context adversarial reviewer (ez-attack)
  agents/ez-verifier.md  fresh-context finding disprover (ez-secure)
  tests/*.test.sh        inject.test.sh (hook levels), rules.test.sh (the two rule lists agree), report.test.sh (PDF renders)
  skills/ez-secure/check.py selftest   validator for ledger + findings
  skills/ez-eval/stats.py selftest     pass rate, CI, pass@k, pass^k from trial JSONL
```

## Develop

```sh
sh plugins/ezstacks/tests/inject.test.sh               # hook levels and subagent JSON
sh plugins/ezstacks/tests/rules.test.sh                # the two rule lists agree
sh plugins/ezstacks/tests/report.test.sh               # the report template renders to PDF
python3 plugins/ezstacks/skills/ez-secure/check.py selftest
python3 plugins/ezstacks/skills/ez-eval/stats.py selftest
claude plugin validate plugins/ezstacks
```

CI runs the tests on every push.

## Credits

Inspired by [pstack](https://github.com/cursor/plugins) by poteto, [ponytail](https://github.com/DietrichGebert/ponytail) by DietrichGebert, and [security-audit-skill](https://github.com/cloudflare/security-audit-skill) by Cloudflare.

## License

MIT. See [LICENSE](LICENSE).
