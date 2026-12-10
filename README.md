# Continuous Language Generation Under Verifiable Constraints

How does a continuous diffusion language model respond when a constraint rules out a previously feasible solution? The beam study paired cantilever tasks with exact rational feasibility checks. The next calibration uses three-coloring to test the same NVIDIA Sigma 3B Instruct checkpoint on shorter, enumerable tasks.

## Verified evidence

| Study | Result |
| --- | --- |
| Legacy held-out evaluation | All 2,400 verdicts reproduced. On titanium-infeasible tasks, `v4_s5` chose titanium in 156/160 draws and passed 0/160. The paired intervals quantify task uncertainty for the compared checkpoints. [Legacy closure](legacy/CLOSURE.md) |
| Sigma native GPU smoke | The pinned checkpoint generated in BF16 on one A100. All 16 draws regraded and the repeated seed reproduced all 256 raw token IDs on the arithmetic probe. Median synchronized latency was 6.40 s and peak reserved VRAM was 7.38 GiB. [G2 report](docs/EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| Sigma sizing calibration | The run returned 56/64 draws. All 28 bare JSON responses met their requested format. Neither arm produced an exact physical pass in its 28 saved draws. [Calibration report](docs/EXPERIMENTS/sigma-g25-calibration-v1/report.md) |
| Beam closure | Across both Sigma runs, all 72 saved draws chose aluminum and a 50 mm width. Every design failed the physical oracle. Cantilever G3 is closed. [Decision](docs/EXPERIMENTS/sigma-g25-calibration-v1/decision.md) |
| Coloring calibration | Two exact solvers certify 18 graphs in six matched families. The 1.5B T4 reference reached 5/18 easy and 0/18 intermediate passes after one worked-example revision, below both frozen thresholds. Native Sigma remains staged, and the trajectory study is on hold. [Report](docs/EXPERIMENTS/sigma-coloring-calibration-v1/report.md) |

## Experimental design

Within a family, force, length, safety factor and deflection limit stay fixed. Switch pairs remove a material from the solver-certified feasible set. Sham pairs keep that set intact. The scheduler freezes task IDs, arm-specific prompts and independent draw seeds. Archive verification regrades the saved text with the same physical oracle.

The G2.5 calibration compares the original wrapped response instruction with an answer-only JSON instruction. Both use the same checkpoint, tasks and denoising recipe. The analysis records format compliance, viable material selection and actual sizing success for each arm. [Frozen protocol](docs/EXPERIMENTS/sigma-g25-calibration-v1/protocol.md)

In the coloring pilot, one added edge rules out some valid color partitions. A matched redundant edge preserves every valid partition. The competence and recovery gates determine whether to spend compute on inspecting denoising states. [Domain decision](docs/DECISIONS/ADR-0005-coloring-pilot.md)

## CPU reproduction

Run from this directory in PowerShell. The isolated test environment uses Python 3.12 and the pinned requirements.

```powershell
python -m venv --without-pip .venv
python -m pip --python .venv install -r requirements-test.txt
python -m pip --python .venv install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -m pytest -q
$crl = '.\.venv\Scripts\crl.exe'
& $crl data prepare --split fixture --seed 20261208 --switch-families 2 --sham-families 2 --out runs/mock-tasks.jsonl
& $crl schedule --config configs/smoke/mock.json --tasks runs/mock-tasks.jsonl --protocol docs/EXPERIMENTS/mock-beam-v1/protocol.md --out runs/mock-beam-v1
& $crl infer --run-dir runs/mock-beam-v1 --max-new-records 2
& $crl infer --run-dir runs/mock-beam-v1 --resume
& $crl report --run-dir runs/mock-beam-v1 --out exports/mock-beam-v1
& $crl export --run-dir runs/mock-beam-v1 --out exports/mock-beam-v1.zip
& $crl verify --archive exports/mock-beam-v1.zip
```

The fixture uses scripted completions to exercise regrading across 64 frozen slots. Use fresh output paths when repeating the commands. Exit code 0 means the requested command succeeded, 2 signals invalid input or artifacts, 3 signals an incomplete evaluation or a budget stop, and 4 signals a blocked capability or unsafe resume. `--dry-run` computes a data, schedule or inference plan without creating files or downloading a model.

## Repository guide

| Path | Contents |
| --- | --- |
| [src/continuous_rlvr](src/continuous_rlvr) | Exact oracle, task generator, native Sigma adapter and archive verifier |
| [configs](configs) and [scripts](scripts) | Runnable smoke settings and bounded launchers |
| [tests](tests) | CPU tests for task generation, scheduling, grading, archive integrity and resume |
| [docs](docs/README.md) | Protocols, claims, evidence, decisions and execution instructions |
| [legacy](legacy/README.md) | Frozen Verifier-RL provenance and held-out regrade |

For native runs and independent archive verification, use the [reproduction guide](docs/REPRODUCIBILITY.md). For the project chronology and supporting records, see [research milestones](docs/HISTORY.md).
