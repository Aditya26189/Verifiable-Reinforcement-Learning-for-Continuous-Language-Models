# Project status

Updated 9 December 2026, 20:06 IST. Branch `research/continuous-rlvr`. Frozen source commit `941d2a429d90384d57f4e2ccef087cda88530032`.

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 source and security | PASS for the pinned smoke target | [Model and source audit](LITERATURE/sigma-capabilities.md), [competing work](LITERATURE/index.md), [input hashes](INPUTS.json) |
| G1 CPU infrastructure | PASS | Clean editable installation, 21 passing tests, Ruff checks, 85% CPU-path statement coverage, and [64 independently regraded fixture completions](EXPERIMENTS/mock-beam-v1/report.md) |
| G2 native GPU smoke | PASS | The pinned checkpoint ran in native BF16 on one A100. All 16 archived generations independently regraded. Median synchronized wall time was 6.397 s and peak allocated GPU memory was 7.307 GiB. The frozen strict outcome was 0/16. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| G3 inference diagnostic | NOT_STARTED | Fresh calibration families should measure format adherence, exact sizing success and both recipes' throughput before freezing the paired comparison. [Protocol template](EXPERIMENTS/sigma-development-diagnostic/protocol-template.md) |
| G4–G6 training and replication | NOT_STARTED | The first intervention awaits a diagnostic result and authorized training compute. |

## Verified evidence

The legacy held-out ZIP has 2,400 scheduled draws. The exact audit reproduced all verdicts, all material selections and 27 strict-pass contrasts. In the titanium-infeasible subgroup, v4_s5 was −5.000 pp against reconstructed SFT and −4.375 pp against v4_s4. The 95% intervals were [−8.750, −1.875] and [−8.125, −1.250]. [Legacy closure](../legacy/CLOSURE.md)

The pinned Instruct release lacks AR weights. Ten other Sigma exports ship them, but the audited public API supplies diffusion and greedy speculative execution. The first diagnostic therefore compares inference recipes on the same Instruct checkpoint. External AR comparisons confound the decoding mechanism with checkpoint and training differences. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) · [Comparison decision](DECISIONS/ADR-0004-keep-within-sigma.md)

## Native inference evidence

Runpod A100 Pod `epex9z15yvpgok` completed the frozen smoke and terminated by 20:02 IST. The native archive and both verification receipts are in `runs/verifier-rl-sigma-g2-20261209-142559/`. The arithmetic probe reproduced all 256 raw token IDs on a repeated seed. The beam outputs omitted the required wrapper. Exact regrading after adding only the tags gave 16/16 parseable outputs and 0/16 feasible designs. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)

For later free allocations, a faculty-supervised lab workstation remains a candidate. IIT Kharagpur's 30 November notice lists the central DGX H100 cluster as temporarily unavailable, with a restoration update pending. Its account guide routes student applications through a faculty sponsor. [DGX notice](https://hpc.iitkgp.ac.in/notice) · [HPC access guide](https://hpc.iitkgp.ac.in/HPC-App-Quick-Start-Guide)

## Resources

Runpod's final account check showed no project Pods and a cumulative USD 0.25155 debit for the approved G2 work. The ledger reserves 0.20 GPU-hours for the three allocated Pods and timing margin, leaving 9.80 GPU-hours in the inference ceiling. [Budget ledger](BUDGET.md)
