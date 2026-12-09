# Sigma native inference smoke

**G2 PASS for native execution**, 9 December 2026 IST. The frozen source ZIP ran on one Runpod A100-SXM4-80GB with native BF16, Torch 2.11.0+cu128 and Transformers 5.17.0. The pinned Sigma Instruct weights at `82ec3a7ae90ae4b9d50311ae9cc055202b7d0f30` passed the snapshot hashes and loaded in BF16 without tensor-loading discrepancies. The source ZIP was `d063d050897b7556ab9c915000e0783e6154d4bac67136e795edc19fdce33536` from source commit `941d2a429d90384d57f4e2ccef087cda88530032`.

| Measurement | Observation |
| --- | --- |
| Native generations | 16 scheduled draws on eight fixture tasks. Every response contained EOS, preserved the exact prefix and passed the finite encoder and diffusion-head checks. Each draw used the full 256-token budget. |
| Seed repeat | The arithmetic probe answered 36 and repeated all 256 raw token IDs exactly at seed `20261208`. |
| Checkpoint load wall time | 9.503 s initially and 9.494 s on resume. |
| Synchronized generation wall time | 6.397 s median, 6.541 s p95, 102.663 s across the 16 beam completions. |
| CUDA event time | 6.395 s median and 6.532 s p95. |
| Peak GPU memory | 7.307 GiB allocated and 7.377 GiB reserved. |
| Forward counts | 528 denoiser evaluations and 536 encoder calls per beam completion. Totals were 8,448 and 8,576. |
| Frozen strict oracle | 0/16 strict passes and 0/16 valid wrapped answers. |

The returned `sigma_smoke.zip` has SHA-256 `393d1600a71d7a827d534e33371229f6532f3c366c5d433ab2e3ae7c28b3e520`. The local CPU verifier checked every manifest member and independently regraded 16/16 records. The partial ZIP regraded 2/16 and its two records match the completed archive exactly. Both archives have run hash `344071412eade482f93c39dff69d862cda0d4165cdb303b9009357ffb8eb2baa`. The local evidence directory is `runs/verifier-rl-sigma-g2-20261209-142559/`. It contains both archives, verification receipts, resource receipts and the raw log.

## Output diagnosis

The tokenizer replay placed the first EOS after 34–35 visible tokens and found 220–221 additional raw tokens per draw. The evaluator's EOS label identifies the scoring boundary. Runtime and forward counts include all eight generated blocks. [Tokenizer replay and failure breakdown](../sigma-g25-calibration-v1/report.md)

All 16 decoded outputs were bare JSON with the requested fields and omitted both `<answer>` tags. They all selected `Al6061-T6` and width 50 mm. Heights were 125 mm seven times, 15 mm seven times and 12 mm twice. An exploratory CPU regrade added only the missing wrapper to the exact saved text. It recovered 16/16 parses and 16/16 feasible-material selections. The exact sizing oracle still passed 0/16. Seven draws failed the dimension domain, seven failed both stress and deflection, and two failed mass. The archived 0/16 is the prespecified outcome. The absence of correct loose-cap designs leaves no eligible recovery pairs in this smoke. The next scientific decision requires fresh calibration families that can measure format adherence and exact sizing success before a paired G3 freeze.

## Deployment evidence

Runpod setup Pod `9fty673i4ra9wx` failed before the CUDA probe because the exec request asked for a 30 s wait while the API accepts at most 25 s. Pod `n65zbfsr6o01jf` confirmed native BF16 on an A40 with Torch 2.11.0+cu130, then its system Python rejected the dependency install under PEP 668 before the model loaded. The successful A100 Pod `epex9z15yvpgok` used a virtual environment that inherited the image's CUDA Torch and installed the pinned Transformers dependency inside the environment. The official image digest is `sha256:eee11b3b3872a8c838e35ef48f08b2d5def2080902c7f666831310ca1a0ef2be`. The A100 Pod terminated by 20:02:20 IST. All project Pods were absent from the account at 20:06:23 IST. The observed account debit across setup and smoke was USD 0.25155. [Runpod exec limit](https://docs.runpod.io/api-reference-v2/pods/run-a-command-in-a-pod) · [PEP 668](https://peps.python.org/pep-0668/) · [Budget ledger](../../BUDGET.md)

### Earlier Kaggle attempts

The older Verifier-RL job completed before the two Sigma notebook versions were submitted sequentially.

| Kaggle version | Request | Observed outcome |
| --- | --- | --- |
| `verifier-rl-sigma-instruct-bf16-smoke/1` | `NvidiaL4`, 3600 s | Submitted 11:17 IST. Kaggle returned `enable_gpu: true`, `machine_shape: NvidiaL4` and the CPU image `gcr.io/kaggle-images/python`. The runtime failed the one-native-BF16-device guard at 17.981 s and produced only a log. The log's last event was at 26.195 s. [Kaggle image registry](https://github.com/Kaggle/docker-python) |
| `verifier-rl-sigma-instruct-bf16-smoke/2` | `NvidiaL4X1`, 3300 s | Submitted 11:25:37 IST. `CANCEL_ACKNOWLEDGED` at the 12:31:30 IST poll. Kaggle returned `enable_gpu: false`, `machine_shape: NvidiaL4X1` and `gcr.io/kaggle-private-byod/python`. No device receipt was returned. |

The v1 notebook SHA-256 was `f42f0391d52288aa25bfb5066793fb32964f1f4ff7135e300efd467234b248b4`. Its saved log SHA-256 is `71f3ca25af009c7587d1b790959cb0db34cb5be0caeaa4ce2459bc4e7457a7fa`. The v2 launcher comes from `941d2a429d90384d57f4e2ccef087cda88530032` and its notebook SHA-256 is `fb5d9a6828e611b2b6cb9443da80d850a176dafec5f2729eb4837938251dc7bf`. The frozen payload files compare byte-for-byte between the two staged notebooks, including model config, sampler, prompts, seeds and protocol.

Both staged requests set `enable_gpu` to `true` and supplied the shape through `--accelerator`. The staged kernel metadata omitted `docker_image` and `docker_image_pinning_type`. Both staged and downloaded notebooks omitted the entire `metadata.kaggle` block, including `dockerImageVersionId` and `accelerator`. The image names above came from Kaggle's version metadata. Issue #1197 confirmed stale image pins for TPU pushes. This audit found no local pin to remove. The cause of the GPU allocation outcomes remains unverified. Kaggle documents L4 access for a limited set of competitions. [Issue #1197](https://github.com/Kaggle/kaggle-cli/issues/1197) · [Kaggle accelerator policy](https://www.kaggle.com/product-announcements/735239)

Kaggle's displayed GPU quota had no measurable debit. The portable ZIP matches the embedded v2 source archive, and its extracted supervisor returned the expected `BLOCKED_GPU` locally before fetching weights. The verified A100 run used that portable ZIP. [Budget ledger](../../BUDGET.md) · [Portable execution](../../REPRODUCIBILITY.md#portable-g2-bundle)
