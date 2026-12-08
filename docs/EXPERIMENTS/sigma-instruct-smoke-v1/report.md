# Sigma smoke status

**BLOCKED_GPU**, observed 2026-12-08. The isolated environment's preflight and one-hour supervisor each exited 4 before fetching model weights. The current local runtime has zero CUDA devices. The default Kaggle T4 pool lacks native BF16. Earlier L4 status lookup returned 404, so the project's access to a single L4 remains unverified. [Hardware audit](../../LITERATURE/sigma-capabilities.md)

The exact older job `verifier-rl-beam-global-temperature-confirmation/1` was still queued at 21:48 IST. Terminal responses exposed no cancellation ID and Chrome could not be accessed through the browser host or window accessibility. The one-job rule left the staged Sigma notebook local. The original watcher remains active.

The staged notebook comes from clean commit `fc50c96698a388350c650f9bac8d3df9f096d5d4`. The notebook code compiled locally, all 15 bundled Python files matched the committed source, private metadata was confirmed, and attached inputs were empty. The notebook SHA-256 is `f42f0391d52288aa25bfb5066793fb32964f1f4ff7135e300efd467234b248b4`. No Sigma GPU-hours were spent and no native output, latency, GPU memory or benchmark result was observed.

The next execution is the frozen native smoke on one available native-BF16 device using [the tested staging and preflight instructions](../../REPRODUCIBILITY.md). The comparison and post-training method remain gated by measured outcomes.
