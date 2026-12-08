# Sigma smoke status

**BLOCKED_GPU**, updated 9 December 2026 IST. The researcher approved the staged G2 smoke. The isolated environment's preflight and one-hour supervisor previously exited 4 before fetching model weights. The local runtime has zero CUDA devices, and the default Kaggle T4 pool lacks native BF16. Project access to a single L4 remains unverified. [Hardware audit](../../LITERATURE/sigma-capabilities.md)

The exact older job `verifier-rl-beam-global-temperature-confirmation/1` was still queued at 00:59 IST on 9 December. The terminal status interface provided no cancellation session ID. The recovered Chrome tab reached Kaggle, but the private notebook page returned a missing-page message and the homepage displayed Login. The one-job slot remains occupied and the original watcher remains active. [Kaggle cancellation interface](https://www.kaggle.com/docs/mcp)

The staged notebook comes from clean commit `fc50c96698a388350c650f9bac8d3df9f096d5d4`. The notebook code compiled locally, all 15 bundled Python files matched the committed source, private metadata was confirmed, and attached inputs were empty. The notebook SHA-256 is `f42f0391d52288aa25bfb5066793fb32964f1f4ff7135e300efd467234b248b4`. No Sigma GPU-hours were spent and no native output, latency, GPU memory or benchmark result was observed.

The next execution is the frozen native smoke on one available native-BF16 device using [the tested staging and preflight instructions](../../REPRODUCIBILITY.md). Record raw outputs, seed parity, model and runtime identity, synchronized seconds, peak allocated and reserved memory, forward counts, parsing, exact grades, and total device allocation before the G3 freeze.
