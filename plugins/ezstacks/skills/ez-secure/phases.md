# Full audit phases

`<run>` is `~/.ezstacks/security/<repo>/run-<n>/`, and `<prev>` is the newest earlier run if one exists. You are the parent. You coordinate and write every shared file, and agents only return text.

## Phase 0: setup

1. Record the repo name, `git rev-parse HEAD`, profile and budget.
2. If `<prev>` exists, read its ledger and findings. Collect: units not `covered`, `needs_validation` records, and every path changed since `<prev>`'s commit (`git diff --name-only <commit>..HEAD`). These are this run's priorities. Evidence from `<prev>` counts only for unchanged paths.

## Phase 1: reconnaissance

Spawn 1–3 `Explore` agents, one per major area, with this brief:

> Map this area for a security audit. Return: components and what they do; every input surface (HTTP routes, CLI args, files read, env, queues, webhooks, IPC, LLM inputs and outputs); every trust boundary (who controls the data on each side); authn and authz mechanisms and where they're enforced; secrets and how they're loaded; dependencies that parse untrusted data; deployment and config files. Cite file:line for every claim. Don't speculate about vulnerabilities.

Synthesize their results into `architecture.md`: a component list, a boundary table (from, to, data, enforcement point), and the attack-class sections that apply. Then split the surface into ledger units. One unit is one surface behind one boundary, small enough for one hunter. Write `coverage-ledger.json` (see formats.md) and run the validator.

## Phase 2: hunting

For each `pending` unit, spawn an `Explore` hunter, all independent hunters in one message. Brief:

> You are hunting unit `<id>`: `<surface>` across `<boundary>`, in `<paths>`. Attack classes: `<the matching sections of attack-classes.md, pasted>`. For each class, trace untrusted input from where it enters to where it's used. Report two lists. **Candidates:** title, class, file:line of source and sink, the trace, why existing controls don't stop it, and what result an attacker gets. **Checked:** each class you examined and found controlled, with the control's file:line. Don't run code, and don't edit files.

When each returns:
- Add its candidates to a working list and dedupe by sink plus root cause.
- Set the unit to `covered` with `evidence` taken from its Checked list, or `deferred` with a reason if the hunter couldn't finish.
- Run the validator.

**Coverage critic** (standard: one pass; deep: two). Spawn one `Explore` agent with `architecture.md` and the ledger:

> Find what this audit has not covered: surfaces missing from the ledger, units marked covered whose evidence doesn't support it, attack classes that apply but weren't checked. Return new units and challenged units, with file:line.

Add the new units as `pending`, hunt them, and re-open the challenged ones.

## Phase 3: candidate validation

For each unique candidate, spawn a fresh `ezstacks:ez-verifier` with the candidate, the relevant file paths, and whether a no-network sandbox is available. Never reuse the hunter, and never pass the hunter's confidence. The verifier returns one verdict:

- **confirmed**: the full trace holds, no control stops it, and the result is observed (sandbox) or bounded tightly enough to be certain.
- **needs_validation**: the trace is source-grounded, but exactly one fact is unresolved. Name it.
- **rejected**: disproved. Say by what (a control at file:line, an unreachable path, a wrong assumption).

## Phase 4: structured output

Write every candidate, including rejected ones, to `findings.json`, one record each (formats.md). Assign severity to confirmed records only, from impact and likelihood. Run the validator with the ledger and fix every error.

## Phase 5: record verification

For every `confirmed` and `needs_validation` record (deep: all records), spawn a fresh `ezstacks:ez-verifier` asked only to check the record's claims: every file:line exists and says what the record says, the trace is complete, the severity matches the impact. If it finds a material error, correct the record, give the corrected record to another fresh verifier, and run the validator again.

## Phase 6: reporting

Derive the reports from `findings.json` and the ledger only. Add nothing new at this stage.

- `REPORT.md`: verdict counts; confirmed findings by severity (location, impact, reproduction, smallest fix); coverage summary (units covered / deferred / out of scope, with reasons); what the next run should target.
- `NEEDS-VALIDATION.md`: each open lead, with the exact missing fact and how to resolve it.

Write in target-neutral language: describe the weakness and fix, not exploit chains beyond what proves the finding. End your chat reply with the counts, the top confirmed finding, and the run path.
