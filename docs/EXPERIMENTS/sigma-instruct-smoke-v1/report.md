# Sigma smoke status

**BLOCKED_GPU**, 9 December 2026 IST. The older Verifier-RL job is complete. The terminal authenticated with the project account and submitted the two versions sequentially under the one-job guard.

| Kaggle version | Request | Observed outcome |
| --- | --- | --- |
| `verifier-rl-sigma-instruct-bf16-smoke/1` | `NvidiaL4`, 3600 s | Submitted 11:17 IST. Kaggle returned the CPU image in version metadata. The runtime failed the one-native-BF16-device guard at 17.981 s and produced only a log. The log's last event was at 26.195 s. [Kaggle image registry](https://github.com/Kaggle/docker-python) |
| `verifier-rl-sigma-instruct-bf16-smoke/2` | `NvidiaL4X1`, 3300 s | Submitted 11:25:37 IST. Still queued at 12:06:51 IST. Kaggle's version metadata showed the requested shape and `enable_gpu: false`. Actual hardware remains unobserved. The wrapper logs the hardware before the same guard. |

The v1 notebook SHA-256 was `f42f0391d52288aa25bfb5066793fb32964f1f4ff7135e300efd467234b248b4`. Its saved log SHA-256 is `71f3ca25af009c7587d1b790959cb0db34cb5be0caeaa4ce2459bc4e7457a7fa`. The v2 launcher comes from `941d2a429d90384d57f4e2ccef087cda88530032` and its notebook SHA-256 is `fb5d9a6828e611b2b6cb9443da80d850a176dafec5f2729eb4837938251dc7bf`. The frozen payload files compare byte-for-byte between the two staged notebooks, including model config, sampler, prompts, seeds and protocol.

There is no returned native evidence archive. The only executed measurement so far is v1's allocation check and platform elapsed time. Model loading, raw generations, seed parity, numerical stability, synchronized latency, memory, forward counts and exact grades remain unmeasured. The account showed no GPU-quota debit at its displayed precision. The read-only collector for version 2 downloads its terminal outputs and independently regrades any returned smoke ZIP. [Budget ledger](../../BUDGET.md)
