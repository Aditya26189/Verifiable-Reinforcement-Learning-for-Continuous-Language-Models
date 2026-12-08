# Project status

Updated 2026-12-08T16:18:45Z. Branch `research/continuous-rlvr`. Last verified code commit `fc50c96698a388350c650f9bac8d3df9f096d5d4`.

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 source and security | PASS for the pinned smoke target | [Model and source audit](LITERATURE/sigma-capabilities.md), [competing work](LITERATURE/index.md), [input hashes](INPUTS.json) |
| G1 CPU infrastructure | PASS | Clean editable installation, 21 passing tests, Ruff checks, 85% CPU-path statement coverage, and [64 independently regraded fixture completions](EXPERIMENTS/mock-beam-v1/report.md) |
| G2 native GPU smoke | BLOCKED | Local preflight found zero CUDA devices and exited 4. The older Kaggle job is still queued. [Smoke status and resume command](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| G3 inference diagnostic | NOT_STARTED | An audited 32-task development preview has 16 disjoint families. Freeze settings and sample count after real smoke. |
| G4–G6 training and replication | NOT_STARTED | The first intervention awaits a diagnostic result and authorized training compute. |

## Verified evidence

The legacy held-out ZIP has all 2,400 scheduled draws. The exact oracle reproduced every verdict. The two primary legacy task-paired intervals also reproduced to numerical precision. [Legacy audit](../legacy/README.md)

Sigma's pinned Instruct release lacks a native AR readout. The working comparison is a proposed test of material switching under paired mass constraints, with a sham control. The diagnostic remains one-domain and the current intervals are pointwise. [Comparison decision](DECISIONS/ADR-0002-sigma-comparison.md)

## Blocker and next command

The exact terminal status was `QUEUED` at 21:48 IST. The status, metadata and output calls provided no cancellation session ID. Chrome's browser access host was unavailable and its window accessibility capture failed. The watcher remains active for the old experiment. The project follows the user's one-job rule.

The private notebook bundle is staged at `runs/kaggle-sigma-smoke`. Once the existing job is terminal and a compatible authorized free slot is available, use the one-hour Kaggle command in [Reproducibility](REPRODUCIBILITY.md#kaggle-staging). For another already authorized compatible device, the direct command is:

```powershell
python scripts/run_sigma_smoke.py --snapshot inputs/sigma-82ec3a7 --out runs/sigma-gpu-smoke
```

## Resources

Sigma used 0 of 10 GPU-hours and USD 0. The proposed first smoke uses at most one GPU-hour. Time, memory, compatibility and pass rates remain unmeasured. [Budget ledger](BUDGET.md)
