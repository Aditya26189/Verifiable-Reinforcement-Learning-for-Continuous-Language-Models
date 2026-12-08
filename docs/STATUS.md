# Project status

Updated 2026-12-08T19:29:14Z (9 December, 00:59 IST). Branch `research/continuous-rlvr`. Last verified code commit `fc50c96698a388350c650f9bac8d3df9f096d5d4`.

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 source and security | PASS for the pinned smoke target | [Model and source audit](LITERATURE/sigma-capabilities.md), [competing work](LITERATURE/index.md), [input hashes](INPUTS.json) |
| G1 CPU infrastructure | PASS | Clean editable installation, 21 passing tests, Ruff checks, 85% CPU-path statement coverage, and [64 independently regraded fixture completions](EXPERIMENTS/mock-beam-v1/report.md) |
| G2 native GPU smoke | BLOCKED | The researcher approved the existing one-hour smoke. The local runtime lacks CUDA and the existing Kaggle job remains queued. [Smoke status](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| G3 inference diagnostic | NOT_STARTED | The [protocol template](EXPERIMENTS/sigma-development-diagnostic/protocol-template.md) specifies the estimand, controls, timing and decision criteria. Freeze throughput-dependent settings after real smoke. |
| G4–G6 training and replication | NOT_STARTED | The first intervention awaits a diagnostic result and authorized training compute. |

## Verified evidence

The legacy held-out ZIP has 2,400 scheduled draws. The exact audit reproduced all verdicts, all material selections and 27 strict-pass contrasts. In the titanium-infeasible subgroup, v4_s5 was −5.000 pp against reconstructed SFT and −4.375 pp against v4_s4. The 95% intervals were [−8.750, −1.875] and [−8.125, −1.250]. [Legacy closure](../legacy/CLOSURE.md)

The pinned Instruct release lacks AR weights. Ten other Sigma exports ship them, but the audited public API supplies diffusion and greedy speculative execution. The first diagnostic therefore compares inference recipes on the same Instruct checkpoint. External AR comparisons confound the decoding mechanism with checkpoint and training differences. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) · [Comparison decision](DECISIONS/ADR-0004-keep-within-sigma.md)

## Blocker and next command

The exact terminal status was `QUEUED` at 00:59 IST on 9 December. The status interface provided no cancellation session ID. The reopened Chrome tab reached Kaggle and the site showed a signed-out session. The watcher remains active for the old experiment and the one-job slot remains occupied.

The private notebook bundle is staged at `runs/kaggle-sigma-smoke`. Once the existing job is terminal and a compatible authorized free slot is available, use the one-hour Kaggle command in [Reproducibility](REPRODUCIBILITY.md#kaggle-staging). For another already authorized compatible device, the direct command is:

```powershell
python scripts/run_sigma_smoke.py --snapshot inputs/sigma-82ec3a7 --out runs/sigma-gpu-smoke
```

## Resources

Sigma used 0 of 10 GPU-hours and USD 0. The proposed first smoke uses at most one GPU-hour. Time, memory, compatibility and pass rates remain unmeasured. [Budget ledger](BUDGET.md)
