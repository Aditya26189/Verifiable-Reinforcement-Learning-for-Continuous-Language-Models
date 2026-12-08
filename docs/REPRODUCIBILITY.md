# Reproducibility

## CPU

The [README](../README.md) walks through clean installation, partial inference, resume, report and archive verification. The runtime package uses only the Python standard library. Tests and formatting tools have pinned versions in [requirements-test.txt](../requirements-test.txt). The local environment is Windows on Python 3.12.10. CI configuration repeats the CPU tests and lint on Linux when hosted.

The exact cantilever oracle is a byte-identical copy of the parent project's `verifier_study/beam.py` with SHA-256 `697edeb3f72dc8954c7137c9fba9144693ab178d6c79632dc898ea380b16481c`. Task physics uses positive decimal strings in SI. Task IDs derive from a canonical task spec and family IDs from the four physics parameters held fixed across mass interventions. Each JSONL row stores the oracle-derived mode set outside the model messages. Inspect joint split overlap with `crl data audit --panels <fixture.jsonl> <dev.jsonl>`.

The run freezes config, protocol, canonical tasks, draw schedule, source commit and package fingerprint. Completed slots are individually written before being published atomically. The journal retains interrupted and failed attempts, while resume checks frozen inputs, slot seeds and runtime fingerprint. Freeze and archive digests cover separate canonical content. The ZIP verifier accepts only expected filenames and independently regrades raw completion text.

## Native inference on a compatible GPU

The candidate runtime is CUDA Torch 2.11.0 with Transformers 5.17.0. The prior Kaggle image supplied Torch 2.11.0+cu130. Actual Sigma compatibility remains a smoke outcome. Free disk must accommodate approximately 7.7 GB of model shards, library caches and output. The wrapper reads public pinned files with no HF authentication and applies the source and weight hashes before loading. Preserve the commit and local snapshot paths for resume.

Run the next command on a single native-BF16 GPU after installing the [GPU dependency pin](../requirements-gpu.txt) on that machine. This is a planned GPU command. The CPU preflight and budget stop were tested locally.

```powershell
python scripts/run_sigma_smoke.py --snapshot inputs/sigma-82ec3a7 --out runs/sigma-gpu-smoke
```

Expected outputs are `preflight.json`, an allocation receipt, `run/` with the frozen manifest and raw results, `sigma_smoke_partial.zip` after two completed slots, and `sigma_smoke.zip`. A complete run produces a report. The preflight returns code 4 when the device or runtime stack is unsupported. The supervisor reserves export time and kills any step that exceeds the remaining wall allotment. The notebook adds an outer platform timeout to cover setup.

## Kaggle staging

The stage command creates private notebook metadata and a thin runner bundle from the clean source commit. Its exact file list excludes legacy notebooks, archives and weights. It performs no network operation. Choose the saved Verifier-RL account and keep the one-job project guard. Check the existing queue and available L4 access before submitting a new private job.

```powershell
python scripts/stage_kaggle.py --kernel-id "$env:VERIFIER_RL_KAGGLE_USER/verifier-rl-sigma-instruct-smoke" --out runs/kaggle-sigma-smoke
```

Once the credential owner has an available single L4 slot and the notebook is authorized, the submission template below uses the parent workspace wrapper. The accelerator target is `NvidiaL4` and the runtime itself verifies exactly one native-BF16 device. [Kaggle CLI accelerator IDs](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md)

```powershell
..\.venv\Scripts\python.exe -X utf8 ..\verifier_kaggle.py kernels push -p runs/kaggle-sigma-smoke --accelerator NvidiaL4 --timeout 3600
```

On completion, obtain `sigma_smoke.zip` through the same project wrapper and run `crl verify --archive <downloaded-archive>`. Define the balanced diagnostic only after recording actual smoke compatibility and cost. A new runtime or changed protocol needs its own frozen schedule.
