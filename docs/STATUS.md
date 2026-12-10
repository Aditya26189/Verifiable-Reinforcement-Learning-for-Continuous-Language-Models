# Project status

Updated 10 December 2026 IST. Branch `research/continuous-rlvr`. The G2.5 execution bundle uses source commit `a480adde5e857041d5c63fa9d3f11ac675ccbcec`.

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 source and security | PASS for the pinned smoke target | [Model and source audit](LITERATURE/sigma-capabilities.md), [competing work](LITERATURE/index.md), [input hashes](INPUTS.json) |
| G1 CPU infrastructure | PASS | Clean editable installation, 21 passing tests, Ruff checks, 85% CPU-path statement coverage, and [64 independently regraded fixture completions](EXPERIMENTS/mock-beam-v1/report.md) |
| G2 native GPU smoke | PASS | The pinned checkpoint ran in native BF16 on one A100. All 16 archived generations independently regraded. Median synchronized wall time was 6.397 s and peak allocated GPU memory was 7.307 GiB. The frozen strict outcome was 0/16. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| G2.5 baseline calibration | PARTIAL | One A100 produced 56/64 draws before the frozen inference timeout. Every saved draw independently regraded, with 0/28 physical passes per arm. [Calibration report](EXPERIMENTS/sigma-g25-calibration-v1/report.md) |
| Beam G3 inference diagnostic | CLOSED | Each arm could reach at most four passes, below the threshold of six. The 72 archived beam draws had zero physical passes. [Decision](EXPERIMENTS/sigma-g25-calibration-v1/decision.md) |
| Coloring competence and recovery | HOLD, NATIVE STAGED | T4 FP32 reference completed 36/36 under each prompt. The one revised prompt produced 5/18 easy passes, 0/18 intermediate passes and one eligible recovery draw. The T4 devices lack native BF16. [Report](EXPERIMENTS/sigma-coloring-calibration-v1/report.md) |
| G4–G6 training and replication | NOT_STARTED | The first intervention awaits a diagnostic result and authorized training compute. |

## Verified evidence

The legacy held-out ZIP has 2,400 scheduled draws. The exact audit reproduced all verdicts, all material selections and 27 strict-pass contrasts. In the titanium-infeasible subgroup, v4_s5 was −5.000 pp against reconstructed SFT and −4.375 pp against v4_s4. The 95% intervals were [−8.750, −1.875] and [−8.125, −1.250]. [Legacy closure](../legacy/CLOSURE.md)

The pinned Instruct release lacks AR weights. Ten other Sigma exports ship them, but the audited public API supplies diffusion and greedy speculative execution. The first diagnostic therefore compares inference recipes on the same Instruct checkpoint. External AR comparisons confound the decoding mechanism with checkpoint and training differences. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) · [Comparison decision](DECISIONS/ADR-0004-keep-within-sigma.md)

## Native inference evidence

Runpod A100 Pod `epex9z15yvpgok` completed the frozen smoke and terminated by 20:02 IST. The native archive and both verification receipts are in `runs/verifier-rl-sigma-g2-20261209-142559/`. The arithmetic probe reproduced all 256 raw token IDs on a repeated seed. The beam outputs omitted the required wrapper. Exact regrading after adding only the tags gave 16/16 parseable outputs and 0/16 feasible designs. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)

For later free allocations, a faculty-supervised lab workstation remains a candidate. IIT Kharagpur's 30 November notice lists the central DGX H100 cluster as temporarily unavailable, with a restoration update pending. Its account guide routes student applications through a faculty sponsor. [DGX notice](https://hpc.iitkgp.ac.in/notice) · [HPC access guide](https://hpc.iitkgp.ac.in/HPC-App-Quick-Start-Guide)

## Resources

Runpod verified termination of the sole G2.5 A100 Pod by 11:11:19 IST. The balance had decreased by USD 0.52928 at 11:13:10 IST. The free Kaggle T4 reference finished by 20:58:19 IST with zero reserved GPU quota. Its FP16 attempt failed at sampling and its two FP32 runs each completed. The native two-block Sigma plan requires a compatible free BF16 device and the reviewed stack. [Compute ledger](BUDGET.md) · [Coloring report](EXPERIMENTS/sigma-coloring-calibration-v1/report.md)

The inference ledger reserves 0.68 GPU-hours across the Sigma beam stages and the T4 reference, leaving 9.32 GPU-hours under the project ceiling. [Budget ledger](BUDGET.md)

The test suite passed 27 tests. The verifier matched all nine uniform-assignment rates by grading 972 exact assignments. Tokenizer replay matched all 72 completed T4 generations, and archive verification matched all 83 manifest entries across the three T4 returns. The prior EOS audit matched its archived decodes and all 12 CPU native-loop fixtures. Native GPU parity and timing remain pending. [Reproduction guide](REPRODUCIBILITY.md) · [EOS audit](EXPERIMENTS/sigma-coloring-calibration-v1/eos-audit.md)
