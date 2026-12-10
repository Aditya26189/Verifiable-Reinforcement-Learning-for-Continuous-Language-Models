# Project status

Updated 10 December 2026 IST. Branch `research/continuous-rlvr`. The G2.5 execution bundle uses source commit `a480adde5e857041d5c63fa9d3f11ac675ccbcec`.

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 source and security | PASS for the pinned smoke target | [Model and source audit](LITERATURE/sigma-capabilities.md), [competing work](LITERATURE/index.md), [input hashes](INPUTS.json) |
| G1 CPU infrastructure | PASS | Clean editable installation, 21 passing tests, Ruff checks, 85% CPU-path statement coverage, and [64 independently regraded fixture completions](EXPERIMENTS/mock-beam-v1/report.md) |
| G2 native GPU smoke | PASS | The pinned checkpoint ran in native BF16 on one A100. All 16 archived generations independently regraded. Median synchronized wall time was 6.397 s and peak allocated GPU memory was 7.307 GiB. The frozen strict outcome was 0/16. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| G2.5 baseline calibration | PARTIAL | One A100 produced 56/64 draws before the frozen inference timeout. Every saved draw independently regraded, with 0/28 physical passes per arm. [Calibration report](EXPERIMENTS/sigma-g25-calibration-v1/report.md) |
| G3 inference diagnostic | HOLD | Each arm can reach at most four passes with its missing draws. The planning threshold is six. [Decision](EXPERIMENTS/sigma-g25-calibration-v1/decision.md) |
| G4–G6 training and replication | NOT_STARTED | The first intervention awaits a diagnostic result and authorized training compute. |

## Verified evidence

The legacy held-out ZIP has 2,400 scheduled draws. The exact audit reproduced all verdicts, all material selections and 27 strict-pass contrasts. In the titanium-infeasible subgroup, v4_s5 was −5.000 pp against reconstructed SFT and −4.375 pp against v4_s4. The 95% intervals were [−8.750, −1.875] and [−8.125, −1.250]. [Legacy closure](../legacy/CLOSURE.md)

The pinned Instruct release lacks AR weights. Ten other Sigma exports ship them, but the audited public API supplies diffusion and greedy speculative execution. The first diagnostic therefore compares inference recipes on the same Instruct checkpoint. External AR comparisons confound the decoding mechanism with checkpoint and training differences. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) · [Comparison decision](DECISIONS/ADR-0004-keep-within-sigma.md)

## Native inference evidence

Runpod A100 Pod `epex9z15yvpgok` completed the frozen smoke and terminated by 20:02 IST. The native archive and both verification receipts are in `runs/verifier-rl-sigma-g2-20261209-142559/`. The arithmetic probe reproduced all 256 raw token IDs on a repeated seed. The beam outputs omitted the required wrapper. Exact regrading after adding only the tags gave 16/16 parseable outputs and 0/16 feasible designs. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)

For later free allocations, a faculty-supervised lab workstation remains a candidate. IIT Kharagpur's 30 November notice lists the central DGX H100 cluster as temporarily unavailable, with a restoration update pending. Its account guide routes student applications through a faculty sponsor. [DGX notice](https://hpc.iitkgp.ac.in/notice) · [HPC access guide](https://hpc.iitkgp.ac.in/HPC-App-Quick-Start-Guide)

## Resources

Runpod verified termination of the sole G2.5 A100 Pod by 11:11:19 IST. The balance had decreased by USD 0.52928 at 11:13:10 IST and there were zero active calibration Pods. The next research step is a simpler enumerable task with a T4-compatible model and its own protocol. [Compute ledger](BUDGET.md) · [Decision](EXPERIMENTS/sigma-g25-calibration-v1/decision.md)

The inference ledger reserves 0.45 GPU-hours across G2 and G2.5, leaving 9.55 GPU-hours under the project ceiling. [Budget ledger](BUDGET.md)

Local verification passed 24 tests and the README's 64-slot CPU round trip. The archived G2 run regraded 16/16. The portable G2.5 source fingerprint, prompts and schedule matched the committed freeze. [Evidence inventory](EVIDENCE.md)
