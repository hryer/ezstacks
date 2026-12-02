---
name: ez-secure
description: Security guidance and source-first security audits. By default it answers a security question or reviews one area without writing files. On an explicit request ("security audit this codebase", "pen-test this repo", "full security review") it runs a six-phase audit where a separate agent tries to disprove every finding, and it writes a coverage ledger, findings.json and REPORT.md outside the repo. Use for /ez-secure, security questions, vulnerability review, threat modeling, or security audits.
argument-hint: "[question | area | 'full audit'] [quick|standard|deep] [budget N]"
---

# ez-secure

Find failures of real trust boundaries, prove them, and say honestly what was not checked. A list of plausible issues is not an audit. A finding needs an affected principal, a resource, and an outcome the system was supposed to prevent.

## Pick the mode first

| The user... | Mode | Writes files? |
|---|---|---|
| asks a security question, wants one area or one diff reviewed, or wants a finding triaged | **Guidance** | No |
| explicitly asks to audit or pen-test the codebase, asks for a full/comprehensive/end-to-end security review, or asks for report files | **Full audit** | Yes, outside the repo |

If it could be either, ask one question before creating any files. Guidance mode uses whatever parts of this skill fit, and can spawn focused agents that report back.

## Five rules that never bend

1. **The finder never judges.** Every candidate goes to a fresh `ezstacks:ez-verifier` whose job is to disprove it.
2. **Confirm only real boundary failures.** Without a complete source-to-sink trace and an observed or tightly bounded result, a lead stays `needs_validation` and names the one missing fact.
3. **Severity is impact times likelihood**, not distance from a checklist. Only `confirmed` records get a severity.
4. **A missing second layer is not a vulnerability.** If layer A stops the attack, missing layer B is a hardening note, not a finding.
5. **One run is a sample.** Repeat runs find what the first missed, so every run reads the last one's ledger and targets its gaps.

## Full audit

Output goes to `~/.ezstacks/security/<repo>/run-<n>/`, where `n` is one more than the highest existing run. The parent (you) is the only writer of shared files. Agents return text and the parent records it.

| Phase | What happens | Writes |
|---|---|---|
| 1 Recon | Map the architecture, trust boundaries and input surfaces. Split them into ledger units. | `architecture.md`, `coverage-ledger.json` |
| 2 Hunt | Isolated hunters take ledger units with matching attack classes. A coverage critic looks for gaps. | candidates, ledger updates |
| 3 Validate | A fresh verifier tries to disprove each unique candidate. | verdict per candidate |
| 4 Record | Every candidate becomes one record with one of three verdicts. | `findings.json` |
| 5 Re-verify | Fresh verifiers re-check every final source claim. Replaced records get another verifier. | corrected records |
| 6 Report | Reports are derived only from verified records and the ledger. | `REPORT.md`, `NEEDS-VALIDATION.md` |

Run the validator after creating the ledger, after every ledger update, after writing findings, and after every phase 5 change:

```sh
python3 "<skill-dir>/check.py" ledger   <run>/coverage-ledger.json
python3 "<skill-dir>/check.py" findings <run>/findings.json <run>/coverage-ledger.json
```

Fix every error it prints before moving on.

Step-by-step instructions are in [phases.md](phases.md). File formats are in [formats.md](formats.md). Hunting prompts are in [attack-classes.md](attack-classes.md), and you load only the sections recon says apply.

## Profiles and budget

| Profile | Breadth | Evidence bar |
|---|---|---|
| `quick` | Internet-facing and auth units only, one hunter per unit, no critic | Same |
| `standard` (default) | Every pending unit, one critic pass | Same |
| `deep` | Two hunters per unit with different class sets, two critic passes, phase 5 on all records | Same |

A budget (`budget 20`) caps agent invocations. Count them. When the cap is reached, mark the remaining units `deferred` with reason `budget` and go straight to phase 4.

## Executing target code

Run target code only inside an OS sandbox with no network, such as a container with `--network none` or Claude Code's sandboxed Bash. With no sandbox, don't run it: the lead stays `needs_validation` with missing fact "runtime confirmation". Never run against production, never use real credentials, and never send traffic beyond localhost.

## Claude Code mapping

Recon and hunters are `Explore` agents (read-only, results returned as text). Verifiers are `ezstacks:ez-verifier`. Launch independent hunters in one message so they run in parallel.
