# Sigma baseline calibration protocol

## Question

Can the pinned Sigma Instruct checkpoint size a feasible cantilever when the requested answer is a single bare JSON object? The archived G2 run produced bare JSON in all 16 draws. Adding the omitted tags recovered every parse and yielded zero feasible designs. [G2 output audit](g2-output-audit.json)

## Panel and arms

Freeze 16 tasks from eight matched mass-cap families at generator seed `2026120901`. Three families rule out titanium, three rule out aluminum, and two retain all four materials. The sham arms include much larger feasible regions. The exact oracle certifies every material set and the count of feasible integer designs. Store those labels outside model messages. Exclude existing smoke and development families and reserve all eight calibration families from future confirmation. [Task manifest](tasks.jsonl) · [Panel audit](panel-audit.json)

Compare `wrapped-v1`, the historical prompt and parser, with `bare-json-v1`, which requests a single JSON object as the entire response. Change only the output instruction. Hold the task, units, material list order, geometry and physical constraints fixed. The treatment includes the instruction to return only the object. Interpret any difference as an effect of the output prescription as a whole.

Use native BF16 and the pinned checkpoint, batch size one, unchanged chat template with thinking disabled, DDIM-32, log-SNR, block size 32, CFG 3.0 and score temperature 0.3. The model generates 256 tokens per draw. Grade the text before the first EOS and charge all generated tokens. Schedule two independent draws per task and arm, 32 per arm and 64 total. The existing scheduler alternates arm order and derives slot seeds from master seed `2026120902`.

## Evaluation

The baseline competence measure is exact physical passes out of 32 completed slots per arm, with counts by stratum and mass-cap case. Use the shared exact oracle on either one valid wrapped object or one complete bare JSON object. A parse failure remains in the denominator. Preserve the historical wrapped grade in every record. Also report physical passes satisfying each arm's own response contract. Preserve malformed outputs, tag errors, infeasible material choices, dimensional violations and overlapping stress, deflection and mass failures.

Report schema extraction, valid dimension domain, feasibility of the selected material, distinct material-and-dimension triples, and material and geometry frequency distributions with their extractable denominators. Include visible and raw completion lengths, synchronized elapsed time, CUDA event time, peak memory and both forward counts. Retain per-draw verdicts. Regrade the archive locally. A partial run reports its completed count and missing slots. The final arm comparison requires all 64 slots. Treat this small family panel as calibration.

## Allocation and decision

Plan a single 22-minute allocation including setup and teardown, with 720 seconds for inference and the seed probe. G2 implies 409 seconds at its median or 419 seconds at its p95 for 64 completions. Reserve the remaining time for startup, dependencies, snapshot verification, loading and export. A paid run requires separate approval. [Resource ledger](../../BUDGET.md)

- **GO to G3 planning** if one variant produces at least six exact physical passes across at least three families and the projected budget can support at least 30 eligible invalidated-correct draws across at least 15 distinct switch families. Treat that target as an information-yield heuristic. Use fresh development families to estimate the invalidation rate and freeze the actual comparison there.
- **HOLD** if physical passes are sparse or the recovery denominator is too uncertain. Allow one follow-up on new calibration families if failures expose a specific correctable issue.
- **DOMAIN-PIVOT** if low competence persists or the full initial calibration yields zero exact passes without a specific correctable issue. A simpler domain must supply exact feasibility, identifiable modes and a runnable baseline.

The prompt comparison runs without tracing. A separate trace parity experiment is conditional on ordinary calibration evidence and applicable compute authorization. [Trace decision](trace-readiness.md)
