# Project status

Updated 9 December 2026, 12:06 IST. Branch `research/continuous-rlvr`. The retry launcher is `941d2a429d90384d57f4e2ccef087cda88530032` and the frozen inference files match the original staged payload byte-for-byte.

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 source and security | PASS for the pinned smoke target | [Model and source audit](LITERATURE/sigma-capabilities.md), [competing work](LITERATURE/index.md), [input hashes](INPUTS.json) |
| G1 CPU infrastructure | PASS | Clean editable installation, 21 passing tests, Ruff checks, 85% CPU-path statement coverage, and [64 independently regraded fixture completions](EXPERIMENTS/mock-beam-v1/report.md) |
| G2 native GPU smoke | BLOCKED | Version 1 failed its accelerator guard on the CPU image. Version 2 was still queued after 41 minutes. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| G3 inference diagnostic | NOT_STARTED | The [protocol template](EXPERIMENTS/sigma-development-diagnostic/protocol-template.md) specifies the estimand, controls, timing and decision criteria. Freeze throughput-dependent settings after real smoke. |
| G4–G6 training and replication | NOT_STARTED | The first intervention awaits a diagnostic result and authorized training compute. |

## Verified evidence

The legacy held-out ZIP has 2,400 scheduled draws. The exact audit reproduced all verdicts, all material selections and 27 strict-pass contrasts. In the titanium-infeasible subgroup, v4_s5 was −5.000 pp against reconstructed SFT and −4.375 pp against v4_s4. The 95% intervals were [−8.750, −1.875] and [−8.125, −1.250]. [Legacy closure](../legacy/CLOSURE.md)

The pinned Instruct release lacks AR weights. Ten other Sigma exports ship them, but the audited public API supplies diffusion and greedy speculative execution. The first diagnostic therefore compares inference recipes on the same Instruct checkpoint. External AR comparisons confound the decoding mechanism with checkpoint and training differences. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) · [Comparison decision](DECISIONS/ADR-0004-keep-within-sigma.md)

## Current Kaggle job

The older job returned `COMPLETE` at 11:15 IST. The exact Sigma job is `adityasingh26189/verifier-rl-sigma-instruct-bf16-smoke/2`. A read-only terminal collector is monitoring that version for up to six hours and verifies any returned archive. Chrome reached the private run page, which was unavailable while signed out. The terminal status response supplies no session ID for cancellation. [Kaggle cancellation documentation](https://www.kaggle.com/docs/mcp)

The manual step is to sign in to Kaggle in Chrome as `adityasingh26189` and open the private Sigma notebook's version 2 run panel. If it still reads **Queued**, use its **Stop Session** control and wait for terminal status before opening another session. If it is already running, let the collector finish. Once the slot is free, inspect **Settings → Accelerator** for an enabled single free native-BF16 device, such as L4 or A100. This is the prerequisite for a further launch. [Private Sigma notebook](https://www.kaggle.com/code/adityasingh26189/verifier-rl-sigma-instruct-bf16-smoke) · [Kaggle notebook settings](https://www.kaggle.com/docs/notebooks)

## Resources

Kaggle still reported 13.25 free GPU-hours on the account. Sigma shows zero measurable GPU debit. The live v2 cap is 3300 s within the one-hour smoke ceiling. G3 sample count and time allowances await an independently verified native archive. [Budget ledger](BUDGET.md)
