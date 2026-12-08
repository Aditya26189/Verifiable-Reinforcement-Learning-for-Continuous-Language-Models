# Continuous language model RLVR

Can continuous text generation recover a correct design when a constraint makes its preferred material infeasible? This project builds paired cantilever tasks, enumerates viable materials with an exact rational solver, and measures strict correctness, correct-mode coverage and inference cost. The first candidate is the pinned NVIDIA Sigma 3B Instruct release. [Current gates and evidence](docs/STATUS.md)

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

## Native GPU smoke

The smoke uses one native-BF16 CUDA device, pinned public model files, a one-hour wall limit and the same verifier. The exact checkpoint lacks standalone AR weights. This GPU path is prepared and awaits a supported runtime. [Hardware and source audit](docs/LITERATURE/sigma-capabilities.md) · [Portable and Kaggle commands](docs/REPRODUCIBILITY.md)

[Execution charter](AGENTS.md) · [Protocol](docs/plan/01_RESEARCH_PROTOCOL.md) · [Independent legacy audit](legacy/README.md)
