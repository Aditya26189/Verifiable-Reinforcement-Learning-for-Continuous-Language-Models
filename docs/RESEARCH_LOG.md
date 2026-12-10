# Research log

## 2026-12-08

- Installed the supplied charter in a dedicated Git repository. The legacy archive fingerprints and the frozen held-out regrade establish the prior state. [Input inventory](INPUTS.json) · [Legacy regrade](../legacy/README.md)
- Pinned NVIDIA's Instruct snapshot and verified the missing standalone AR head. Looked for overlapping methods through the Dec 4 ReLPO paper and SpecFlow-RL author metadata. Narrowed the first estimand to the response to a provable mode-availability change. [Literature audit](LITERATURE/index.md)
- Implemented exact procedural beam families and an inference harness with explicit synthetic and native paths. Initialized a separate test environment in this project. [Reproduction](REPRODUCIBILITY.md)
- Verified 21 tests and the 64-slot synthetic run, including partial export and resume. Cross-checked the legacy paired intervals. [CPU report](EXPERIMENTS/mock-beam-v1/report.md) · [Legacy audit](../legacy/README.md)
- Staged an audited private notebook and ran the local supervisor preflight. The local runtime lacked CUDA and the previous Kaggle job remained queued. [GPU smoke status](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)

## 2026-12-09 IST

- Rebuilt the complete legacy accuracy and material tables from exact grades. The audit reproduced all 27 strict-pass contrasts and traced four count differences to floating-point geometry at the inclusive slenderness limit. All feasible material sets and verdicts matched. [Legacy closure](../legacy/CLOSURE.md)
- Verified AR readout tensors across the distilled family and reviewed the shared public generation API. Kept the first comparison within the Instruct checkpoint and drafted the G3 estimand and equal-time evaluation. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) · [G3 template](EXPERIMENTS/sigma-development-diagnostic/protocol-template.md)
- Rechecked the existing Kaggle job at 00:59 IST. Chrome reached Kaggle, and its home page showed a signed-out session. G2 approval is recorded and the notebook remains staged locally. [Smoke status](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)
- The old job completed. The approved G2 submission reached the device guard on Kaggle's CPU image. The explicit single-L4 retry remained queued past 30 minutes. The frozen payload matches across versions and the collector is watching the retry. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)
- Preserved the exact legacy contrasts and inspected a read-only trace point after Sigma's output prior. Defined token, RNG and forward-count parity as prerequisites for exploratory tracing. [Claim register](CLAIMS.md) · [Trace check](EXPERIMENTS/sigma-development-diagnostic/protocol-template.md#mechanistic-trace-after-native-validation)
- Confirmed v2 cancellation and audited both submissions for image pins. Exported the exact portable source archive and reproduced the expected CPU preflight rejection. [Provisioning audit](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) · [Portable execution](REPRODUCIBILITY.md#portable-g2-bundle)
- Completed the frozen native-BF16 G2 smoke on a Runpod A100 and independently regraded the full and partial archives. Diagnosed the missing output wrappers and reproduced 0/16 feasible dimensions after adding only the tags. Verified that all project Pods terminated and reconciled the approved spend. [Native smoke](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) · [Budget ledger](BUDGET.md)
- Replayed the G2 tokenizer path, certified aluminum-removal cases and froze 64 calibration draws with paired format arms. The disjoint panel covers eight families and the portable archive verifies with zero completed slots. Held G3 for fresh competence evidence. [Calibration report](EXPERIMENTS/sigma-g25-calibration-v1/report.md) · [Frozen run](EXPERIMENTS/sigma-g25-calibration-v1/frozen/freeze.json)

## 2026-12-10 IST

- Ran the approved single A100 calibration. The frozen timeout left eight slots incomplete, and all 56 archived records independently regraded. Bare JSON complied with its output contract on every saved draw. Each arm had zero physical passes and could reach at most four even if every missing draw passed. G3 remains on hold. [Calibration results](EXPERIMENTS/sigma-g25-calibration-v1/report.md) · [Compute ledger](BUDGET.md)
- Closed cantilever calibration under the researcher's directive. Regraded the archived beam outputs and confirmed aluminum and width 50 on every one of 72 draws, with zero physical passes. Preserved the stopping decision and the original artifacts. [Beam closure](EXPERIMENTS/sigma-g25-calibration-v1/decision.md)
