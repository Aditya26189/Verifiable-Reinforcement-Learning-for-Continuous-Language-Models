# Sigma smoke status

**BLOCKED_GPU**, 9 December 2026 IST. The older Verifier-RL job is complete. The terminal authenticated with the project account and submitted the two versions sequentially under the one-job guard.

| Kaggle version | Request | Observed outcome |
| --- | --- | --- |
| `verifier-rl-sigma-instruct-bf16-smoke/1` | `NvidiaL4`, 3600 s | Submitted 11:17 IST. Kaggle returned `enable_gpu: true`, `machine_shape: NvidiaL4` and the CPU image `gcr.io/kaggle-images/python`. The runtime failed the one-native-BF16-device guard at 17.981 s and produced only a log. The log's last event was at 26.195 s. [Kaggle image registry](https://github.com/Kaggle/docker-python) |
| `verifier-rl-sigma-instruct-bf16-smoke/2` | `NvidiaL4X1`, 3300 s | Submitted 11:25:37 IST. `CANCEL_ACKNOWLEDGED` at the 12:31:30 IST poll. Kaggle returned `enable_gpu: false`, `machine_shape: NvidiaL4X1` and `gcr.io/kaggle-private-byod/python`. No device receipt was returned. |

The v1 notebook SHA-256 was `f42f0391d52288aa25bfb5066793fb32964f1f4ff7135e300efd467234b248b4`. Its saved log SHA-256 is `71f3ca25af009c7587d1b790959cb0db34cb5be0caeaa4ce2459bc4e7457a7fa`. The v2 launcher comes from `941d2a429d90384d57f4e2ccef087cda88530032` and its notebook SHA-256 is `fb5d9a6828e611b2b6cb9443da80d850a176dafec5f2729eb4837938251dc7bf`. The frozen payload files compare byte-for-byte between the two staged notebooks, including model config, sampler, prompts, seeds and protocol.

Both staged requests set `enable_gpu` to `true` and supplied the shape through `--accelerator`. The staged kernel metadata omitted `docker_image` and `docker_image_pinning_type`. Both staged and downloaded notebooks omitted the entire `metadata.kaggle` block, including `dockerImageVersionId` and `accelerator`. The image names above came from Kaggle's version metadata. Issue #1197 confirmed stale image pins for TPU pushes. This audit found no local pin to remove. The cause of the GPU allocation outcomes remains unverified. Kaggle documents L4 access for a limited set of competitions. [Issue #1197](https://github.com/Kaggle/kaggle-cli/issues/1197) · [Kaggle accelerator policy](https://www.kaggle.com/product-announcements/735239)

There is no returned native evidence archive. Model loading, raw generations, seed parity, numerical stability, synchronized latency, memory, forward counts and exact grades remain unmeasured. The account showed no GPU-quota debit at its displayed precision. The portable ZIP is byte-identical to the v2 source archive, and its extracted supervisor returned the expected `BLOCKED_GPU` locally before fetching weights. [Budget ledger](../../BUDGET.md) · [Portable execution](../../REPRODUCIBILITY.md#portable-g2-bundle)
