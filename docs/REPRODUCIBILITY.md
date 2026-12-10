# Reproducibility

## CPU

The [README](../README.md) walks through clean installation, partial inference, resume, report and archive verification. The runtime package uses only the Python standard library. Tests and formatting tools have pinned versions in [requirements-test.txt](../requirements-test.txt). The local environment is Windows on Python 3.12.10. CI configuration repeats the CPU tests and lint on Linux when hosted.

The exact cantilever oracle is a byte-identical copy of the parent project's `verifier_study/beam.py` with SHA-256 `697edeb3f72dc8954c7137c9fba9144693ab178d6c79632dc898ea380b16481c`. Task physics uses positive decimal strings in SI. Task IDs derive from a canonical task spec and family IDs from the four physics parameters held fixed across mass interventions. Each JSONL row stores the oracle-derived mode set outside the model messages. Inspect joint split overlap with `crl data audit --panels <fixture.jsonl> <dev.jsonl>`.

The run freezes config, protocol, canonical tasks, draw schedule, source commit and package fingerprint. Completed slots are individually written before being published atomically. The journal retains interrupted and failed attempts, while resume checks frozen inputs, slot seeds and runtime fingerprint. Freeze and archive digests cover separate canonical content. The ZIP verifier accepts only expected filenames and independently regrades raw completion text.

## Native inference on an authorized Linux GPU

- Use one assigned CUDA device with NVIDIA compute capability 8.0 or higher and native BF16 reported by PyTorch with emulation disabled. The A100 run peaked at 7.38 GiB reserved. Fit and performance on the 24 GB candidates still require measurement. [Pinned model card](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-3B-instruct/tree/82ec3a7ae90ae4b9d50311ae9cc055202b7d0f30) · [Native G2 evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)
- Prepare Python 3.11–3.13, CUDA-enabled Torch 2.11.0 with a compatible driver, and Transformers 5.17.0 from [the dependency pin](../requirements-gpu.txt). Allow approximately 7.7 GB for model shards plus space for dependency caches and evidence. Confirm permitted Hugging Face access for the pinned public snapshot.
- Request a single-GPU allocation within the relevant protocol cap. On a cluster, use the site's wall-time control. G2.5 proposes 1320 seconds including setup and export. [Compute ledger](BUDGET.md)

### Portable G2 bundle

The 36,729-byte `runs/sigma-g2-portable/sigma-g2-frozen-source.zip` is the exact source archive embedded in staged Kaggle version 2. Its SHA-256 is `d063d050897b7556ab9c915000e0783e6154d4bac67136e795edc19fdce33536`. Rebuild it from the repository if needed.

```bash
git archive --format=zip --output=sigma-g2-frozen-source.zip \
  941d2a429d90384d57f4e2ccef087cda88530032 src/continuous_rlvr \
  configs/smoke/sigma.json requirements-gpu.txt scripts/run_sigma_smoke.py \
  docs/EXPERIMENTS/sigma-instruct-smoke-v1/protocol.md
```

Verify and unpack the bundle and install the Transformers pin before allocating the GPU where possible. Torch with CUDA must already be installed in the selected environment.

The validated Runpod image used an externally managed system Python. With that image, create a virtual environment with `python -m venv --system-site-packages --without-pip .g2-venv` and activate it before installing the dependency pin. The environment inherits the image's CUDA Torch and pip. [Successful runtime](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)

```bash
printf '%s  %s\n' 'd063d050897b7556ab9c915000e0783e6154d4bac67136e795edc19fdce33536' \
  'sigma-g2-frozen-source.zip' | sha256sum --check &&
  python -m zipfile -e sigma-g2-frozen-source.zip sigma-g2 &&
  cd sigma-g2 &&
  python -m pip install -r requirements-gpu.txt
```

In the GPU allocation, shorten the supervisor allowance if setup spent part of the budget. The existing supervisor records the hardware and checks native BF16 and the runtime pins before fetching weights. Exit code 4 indicates an unsupported device or stack.

```bash
CRL_BUNDLED_COMMIT=941d2a429d90384d57f4e2ccef087cda88530032 \
  python scripts/run_sigma_smoke.py --snapshot inputs/sigma-82ec3a7 \
  --out evidence --wall-seconds 3200
```

Retrieve `sigma_smoke.zip` or any partial ZIP, `preflight.json` and `allocation-receipt.json`. Regrade the returned ZIP in a separate environment against the frozen source. A partial archive remains evidence of the completed slots. The extracted bundle compiled locally and its CPU preflight returned 4 before fetching the snapshot.

```bash
PYTHONPATH=src python -m continuous_rlvr.cli verify --archive evidence/sigma_smoke.zip
```

## Archived G2.5 execution procedure

The G2.5 source package is `runs/sigma-g25-portable.zip`. It contains the pinned source and the already frozen 64-slot plan. Its SHA-256 is `1e849c84dbecfa37cc8bee45a6bf084d0e8e2d82916537e47e11aaf800d5d7fe`. Verify the bundle before extracting it into a fresh directory. On the validated Runpod image, use the inherited-Torch virtual environment described above. Install dependencies before allocation where possible. [Source and run hashes](EXPERIMENTS/sigma-g25-calibration-v1/frozen/artifacts.json)

```bash
printf '%s  %s\n' '1e849c84dbecfa37cc8bee45a6bf084d0e8e2d82916537e47e11aaf800d5d7fe' \
  'sigma-g25-portable.zip' | sha256sum --check &&
  python -m zipfile -e sigma-g25-portable.zip sigma-g25
```

Run from the extracted directory with the pinned CUDA stack. Start the allocation timer at provisioning. Reserve time to copy the verified outputs and terminate the allocation. The inference cap is 720 seconds. If the remaining allocation cannot fit inference and export, preserve the completed slots and close the allocation. [Frozen protocol](EXPERIMENTS/sigma-g25-calibration-v1/protocol.md)

```bash
set -eu
export PYTHONPATH="$PWD/src"
export CRL_BUNDLED_COMMIT=a480adde5e857041d5c63fa9d3f11ac675ccbcec
python -m continuous_rlvr.cli doctor --out preflight.json
python -c 'from continuous_rlvr.provenance import runtime_identity; from continuous_rlvr.sigma import check_hardware; check_hardware(runtime_identity(probe_gpu=True))'
python -m continuous_rlvr.cli fetch-sigma --out snapshot
python -m continuous_rlvr.cli doctor --config run/config.json --snapshot snapshot
status=0
timeout --signal=INT --kill-after=10s 720s \
  python -m continuous_rlvr.cli infer --run-dir run --snapshot snapshot || status=$?
python -m continuous_rlvr.cli export --run-dir run --out sigma-g25-results.zip
python -m continuous_rlvr.cli verify --archive sigma-g25-results.zip
test "$status" -eq 0
python -m continuous_rlvr.cli report --run-dir run --out analysis
```

Retain the raw ZIP, preflight, allocation receipt, teardown confirmation and provider debit. Verify the downloaded ZIP locally before extracting. The portable plan and archive round trip passed on CPU.

```sh
crl verify --archive sigma-g25-results.zip &&
  python -m zipfile -e sigma-g25-results.zip sigma-g25-returned &&
  crl report --run-dir sigma-g25-returned --out sigma-g25-analysis
```

The calibration closed at 56 of 64 draws. Preserve the partial archive and its manifest as the final beam evidence. [Closure decision](EXPERIMENTS/sigma-g25-calibration-v1/decision.md)

## Three-coloring calibration

The panel, schema, schedules and solver certificates are frozen. Run from a clean checkout. Set `--snapshot` to the local pinned model directory and set `--out` to a fresh path. The reference uses the cached Qwen snapshot documented in the protocol. Verification requires neither model weights nor a GPU. [Frozen coloring protocol](EXPERIMENTS/sigma-coloring-calibration-v1/protocol.md)

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
$pilot = 'docs/EXPERIMENTS/sigma-coloring-calibration-v1/calibrate.py'
$reference = Join-Path $env:USERPROFILE '.cache/huggingface/hub/models--Qwen--Qwen2.5-0.5B-Instruct/snapshots/7ae557604adf67be50417f59c2c2f167def9a775'
python $pilot run --model reference --snapshot $reference --out runs/coloring-reference
python $pilot verify --out runs/coloring-reference
python $pilot baseline
```

For the completed T4 versions, verify the archive hash from the evidence inventory, extract into a fresh path, then use the same `verify` action on the extracted `coloring-t4` directory. The regrade enforces each runtime identity and the separately frozen worked-example prompt digest. Both FP32 reference runs retain the original panel seeds and strict oracle. [Evidence inventory](EVIDENCE.md) · [T4 runtime freeze](EXPERIMENTS/sigma-coloring-calibration-v1/reference-t4.md)

For native Sigma, use the reviewed Torch 2.11.0 and Transformers 5.17.0 stack on a compatible authorized free Linux GPU. Stage the verified snapshot before allocating GPU time. Use a provider-side expiry of at most 20 minutes including provisioning. Size the outer timeout to the time remaining after provisioning, leaving two minutes for export and cleanup. The runner arms a separate 600-second inference watchdog after model load.

```bash
export PYTHONPATH="$PWD/src"
pilot=docs/EXPERIMENTS/sigma-coloring-calibration-v1/calibrate.py
status=0
timeout --signal=INT --kill-after=5s "$CRL_COLORING_EXECUTION_SECONDS" \
  python "$pilot" run --model sigma --snapshot "$SIGMA_SNAPSHOT" --out runs/coloring-sigma || status=$?
if test -f runs/coloring-sigma/receipt.json; then
  python "$pilot" verify --out runs/coloring-sigma
fi
test "$status" -eq 0
```

Collect the whole run directory and preserve the receipt and all atomic draw files, including a partial prefix. The CPU reference records model and prompt identities independently of the Sigma runner. The local tokenizer preflight confirmed that all 18 Sigma prompts fit at 133–153 input tokens plus the 64-token output cap. The block-stop path remains an isolated audit. [EOS audit](EXPERIMENTS/sigma-coloring-calibration-v1/eos-audit.md)

## Kaggle staging

The stage command creates private notebook metadata and a thin runner bundle from the clean source commit. Its exact file list excludes legacy notebooks, archives and weights. It performs no network operation. Choose the saved Verifier-RL account and keep the one-job project guard. Check the existing queue and available L4 access before submitting a new private job.

```powershell
python scripts/stage_kaggle.py --kernel-id "$env:VERIFIER_RL_KAGGLE_USER/verifier-rl-sigma-instruct-smoke" --out runs/kaggle-sigma-smoke
```

Use the parent workspace wrapper to query the exact version before any later submission. Submit the already staged version 2 payload only after confirming access to one compatible free device. Apply its 3300 s platform cap and the verified accelerator ID. Kaggle documents L4 eligibility for a limited set of competitions. [Kaggle CLI accelerator IDs](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md) · [Kaggle accelerator policy](https://www.kaggle.com/product-announcements/735239)

```powershell
..\.venv\Scripts\python.exe -X utf8 ..\verifier_kaggle.py kernels status adityasingh26189/verifier-rl-sigma-instruct-bf16-smoke/2
```

On completion, obtain `sigma_smoke.zip` through the same project wrapper and run `crl verify --archive <downloaded-archive>`. Define the balanced diagnostic only after recording actual smoke compatibility and cost. A new runtime or changed protocol needs its own frozen schedule.
