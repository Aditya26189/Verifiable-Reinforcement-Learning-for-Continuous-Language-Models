# 05 — Documentation system and mandatory templates

Documentation is part of the code change, not an afterthought. Keep one canonical source for each fact; link rather than duplicate. Every session must leave the next agent able to resume without conversational memory. All timestamps ISO 8601 UTC (local timezone optional), statuses explicit, relative paths where possible. Document observed facts, literature claims, assumptions, proposals and blockers separately. Write concise factual decision rationale, alternatives and validation; do not log private chain-of-thought or pretend exhaustive internal reasoning was captured.

## 1. Required living documents

| File | Purpose / update trigger |
|---|---|
| `README.md` | Goal, current status, quickstart, verified CLI, architecture, actual limitations; update when behavior changes |
| `docs/STATUS.md` | Canonical current state, gate, next exact action, resource ledger; every session and gate |
| `docs/RESEARCH_LOG.md` | Chronological compact record of observations, experiments, changes, failures; append, no rewriting history |
| `docs/DECISIONS/ADR-####-slug.md` | One consequential ambiguous decision, evidence, alternatives, choice, test, revisit; append/supersede |
| `docs/LITERATURE/index.md` | Source register and competitive research matrix; on new verification/gate |
| `docs/LITERATURE/<paper-id>.md` | Verified title, date/rev, venue, methods, assumptions, exact claims, evidence/limits, links, applicability |
| `docs/CLAIMS.md` | Claim-evidence map, confidence/status; update with new results or counterevidence |
| `docs/INPUTS.json` | Immutable raw archive/model/data hashes, origin, availability, license/access and derived artifacts |
| `docs/EXPERIMENTS/index.md` | Every run incl negative/failed, config hash, code SHA, gate, artifact path |
| `docs/EXPERIMENTS/<run_id>/protocol.md` | Frozen preregistration-like protocol before outcomes, assumptions, endpoints, budget |
| `docs/EXPERIMENTS/<run_id>/report.md` | Results, tables, exact denominators, CI, failures, reproducibility, decision |
| `docs/REPRODUCIBILITY.md` | Environment, hardware, dependency lock, exact commands, manifest verification, resume |
| `docs/BUDGET.md` | Actual GPU hours, authorized cost, measured speed/memory, forecast and remaining cap |
| `docs/AI_ASSISTANCE.md` | AI-assisted hypotheses, code, analysis, literature, and actual human review status |
| `docs/BACKLOG.md` | Prioritized tasks, dependencies, explicit gate and acceptance; no duplicate list of finished work |
| `CHANGELOG.md` | User-facing and scientific-behavior changes by date/version, protocol changes called out |
| `docs/LEARNING_NOTES.md` | Explain key math, derivations, API behavior, falsification and ownership questions for researcher |

No unnecessary diary entries about routine typing. Consequential uncertainty includes missing capabilities, alternative model selection, precision changes, sampler math, statistical estimand, data repairs, solver bugs, objective design, failed tests, budget changes, pivot. Record why a choice was made and how it was verified. Never bury failed experiments in only a Git commit message.

## 2. Status template (overwrite current state, preserve history in log)

```markdown
# Project status — <UTC timestamp>
Branch: <actual branch>; last verified code commit: <sha or unavailable>
Current phase/gate: <P#, G#>; status: <enum>
Scientific question: <one sentence>
Scope: <primary/legacy/backup>; protocol version/hash: <actual>

## Completed and verified
- <artifact, command, observed output, evidence path>

## Not run / incomplete / blocked
- <exact reason, affected work, attempted fix and next action>

## Gate decision
<PROCEED | INCONCLUSIVE | STOP | PIVOT | BLOCKED>; evidence links; limitations

## Budget
Authorized paid cost: <...>; actual: <...>; GPU hours used/cap/remaining: <...>
Hardware: <...>; measured throughput/VRAM: <... or not measured>

## Next command
<copyable command or explicit external prerequisite; expected outputs>

## Decisions and risks
<ADR links, unverified assumptions, scientific confounds, user changes preserved>

## Tests and Git
<actual test/lint commands, pass/fail/skip counts; actual commit(s); remaining dirty paths>
```

## 3. Decision record template

```markdown
# ADR-0001 — <decision>
Date: <UTC>; Status: Proposed | Accepted | Superseded | Rejected
Context: <specific uncertainty, constraint and affected phase>
Evidence: <source path/version/function/line or run artifact; verified vs unverified>
Alternatives: <2–3 realistic options and trade-offs>
Decision: <chosen option; autonomous decision or explicit user direction>
Rationale: <concise evidence-based explanation, not private reasoning trace>
Consequences: <scientific validity, engineering cost, risk, compatibility>
Validation: <commands/tests/outcomes; mark not run>
Revisit trigger: <condition or later gate>
Related: <issue, config, commit, run ID, superseding ADR>
```

Example: native AR path not confirmed by remote code inspection → don't retrofit; use standalone documented AR comparator, label training-history confound; add source references and GPU capability test; revisit when same-checkpoint API verified. Example is not a confirmed actual limitation.

## 4. Experiment protocol template (before outcomes)

```markdown
# <run-id> — frozen protocol
Created UTC: ...; freeze commit/tag: ...; protocol SHA: ...
Status: planned | frozen | running | completed | failed | blocked
Purpose: smoke | diagnostic | pilot | confirmatory
Question and hypothesis: ...
Closest prior work and gap: ... (verified sources)
Experimental unit: task/family; training replicate: independent seed pair
Arms, checkpoint hashes, prompts, decoding, training schedules: ...
Data versions, split/family counts and disjointness checks: ...
Planned sample counts, seeds and unique schedule hash: ...
Primary endpoint, estimand, meaningful difference and direction: ...
Secondary outcomes, subgroup definitions, multiplicity plan: ...
Metrics, CIs, missingness, truncation and failure rules: ...
Hardware, precision, budget ceiling, stop conditions, export interval: ...
Acceptance gate and abandonment criteria: ...
Known confounds, limitations and permitted adjustments: ...
Expected raw files and reproduction commands: ...
```

No hash self-reference; protocol SHA covers canonical content excluding field itself, or use separate manifest. Commit protocol before real outcome inspection. Amendments create version and link old, why, timestamp, what data seen. Re-run only affected valid tasks under new protocol; don't mix versions silently.

## 5. Experiment result template (after run)

```markdown
# <run-id> — results
Actual status: complete | partial | failed | blocked
Code SHA, protocol/config/schedule hashes, model/runtime fingerprints: ...
Plan versus execution: planned slots / completed / infra failures / interrupted / model invalid
Regrade and manifest validation: ...

## Results
| Arm | tasks | draws | strict pass@1 | pass@k | correct modes | U | latency | VRAM |
...
Paired contrasts: effect, units, confidence interval, independent units, eligibility counts
Feasibility strata and failure taxonomy: ...
All settings/arms and failed attempts: ...
Figures: raw artifact-derived, axis labels, denominators, confidence bands and caption

## Interpretation
What is supported: ...
Alternative explanations: ...
What is not established: ...
Deviations and data exclusions: ...
Budget actuals and measured projection: ...
Gate decision and next action: ...
Reproduction: exact commands + input/artifact paths + test outputs
```

No metric invented for blocked arms. Do not conflate historical reported counts with current regrading. Include negative findings and precision limits. Do not paste huge raw records into docs; refer to manifest and storage. Provide figures generated from results, not hand-entered numbers. Label exploratory vs confirmatory, model-only vs oracle-aided and actual vs estimated compute.

## 6. Claim register and literature notes

Claim statuses: `OBSERVED` (direct current artifact), `REPORTED` (historical handoff or paper claim), `EXPLORATORY`, `PROPOSED`, `CONTRADICTED`, `UNKNOWN`. Example:

| ID | Claim | Status | Evidence | Caveat / falsifier |
|---|---|---|---|---|
| C-001 | Sigma is a blockwise continuous LM | REPORTED | official paper/model card, pinned revision when verified | code capability check pending |
| C-002 | Continuous RL preserves necessary modes | PROPOSED | protocol | could fail under matched controls |
| C-003 | Legacy RL policies concentrated Ti | REPORTED | legacy handoff and archived evaluation | selected panel, reconstructed SFT, no causal result |

For each literature record: exact title/authors, first posted vs revised date, venue verified separately, links and access timestamp, official code revision/license, summary in your own words, key equation and assumptions, reported benchmark/compute (source page/table), relevant limitation, overlap with our proposed claim, direct follow-ups and open questions. Never assume newest revision means newest method, and never claim novelty based on no search hits. Search for disconfirming papers; distinguish unavailable full text from read abstract. No invented quotations, citations, researcher correspondence or code execution. Keep source excerpts short; no full paper PDFs redistributed without permission.

## 7. Researcher learning and intellectual ownership

In `LEARNING_NOTES.md`, produce concise explanations with derivations and tested toy examples for: (1) continuous embeddings and blockwise vs token autoregression, (2) actual Sigma sampler, schedule, NFE, CFG and precision, (3) discrete decoding vs latent trajectory likelihood, (4) score-function vs pathwise gradients and reference KL, (5) pass@k and correct-mode coverage, (6) paired uncertainty and training replicates, (7) why the chosen research gap is not already solved. Include questions the human should be able to answer independently and references to code/functions. Document AI-generated code and hypotheses with actual human review status (pending if none). The researcher should be able to defend assumptions, reproduce key numbers and explain a negative result. Do not fabricate independent authorship or claim human verification.
