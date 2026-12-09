# Project status

Updated 9 December 2026, 13:07 IST. Branch `research/continuous-rlvr`. Frozen source commit `941d2a429d90384d57f4e2ccef087cda88530032`.

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 source and security | PASS for the pinned smoke target | [Model and source audit](LITERATURE/sigma-capabilities.md), [competing work](LITERATURE/index.md), [input hashes](INPUTS.json) |
| G1 CPU infrastructure | PASS | Clean editable installation, 21 passing tests, Ruff checks, 85% CPU-path statement coverage, and [64 independently regraded fixture completions](EXPERIMENTS/mock-beam-v1/report.md) |
| G2 native GPU smoke | BLOCKED_GPU | Version 1 failed its accelerator guard on the CPU image. Kaggle acknowledged cancellation of version 2 while native hardware was still unverified. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| G3 inference diagnostic | NOT_STARTED | The [protocol template](EXPERIMENTS/sigma-development-diagnostic/protocol-template.md) specifies the estimand, controls, timing and decision criteria. Freeze throughput-dependent settings after real smoke. |
| G4–G6 training and replication | NOT_STARTED | The first intervention awaits a diagnostic result and authorized training compute. |

## Verified evidence

The legacy held-out ZIP has 2,400 scheduled draws. The exact audit reproduced all verdicts, all material selections and 27 strict-pass contrasts. In the titanium-infeasible subgroup, v4_s5 was −5.000 pp against reconstructed SFT and −4.375 pp against v4_s4. The 95% intervals were [−8.750, −1.875] and [−8.125, −1.250]. [Legacy closure](../legacy/CLOSURE.md)

The pinned Instruct release lacks AR weights. Ten other Sigma exports ship them, but the audited public API supplies diffusion and greedy speculative execution. The first diagnostic therefore compares inference recipes on the same Instruct checkpoint. External AR comparisons confound the decoding mechanism with checkpoint and training differences. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) · [Comparison decision](DECISIONS/ADR-0004-keep-within-sigma.md)

## GPU provisioning

The older job returned `COMPLETE` at 11:15 IST. Kaggle acknowledged cancellation of `adityasingh26189/verifier-rl-sigma-instruct-bf16-smoke/2` by 12:31 IST, and the latest notebook status confirmed it. The terminal collector ended. The metadata audit found no outgoing image pin. Kaggle's L4 access is limited to specific competitions. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) · [Kaggle accelerator policy](https://www.kaggle.com/product-announcements/735239)

The next execution requires one authorized free native-BF16 device. The portable ZIP at `runs/sigma-g2-portable/sigma-g2-frozen-source.zip` matches the original v2 source archive byte-for-byte. Its existing supervisor exited 4 on local CPU before fetching weights. [Portable execution](REPRODUCIBILITY.md#portable-g2-bundle)

## Resources

Kaggle still reported 13.25 free GPU-hours on the account. Sigma shows zero measurable GPU debit. The next allocation cap remains 3300 s within the one-hour smoke ceiling. G3 sample count and time allowances await an independently verified native archive. [Budget ledger](BUDGET.md)
