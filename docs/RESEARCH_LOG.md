# Research log

## 2026-12-08

- Installed the supplied charter in a dedicated Git repository. The legacy archive fingerprints and the frozen held-out regrade establish the prior state. [Input inventory](INPUTS.json) · [Legacy regrade](../legacy/README.md)
- Pinned NVIDIA's Instruct snapshot and verified the missing standalone AR head. Looked for overlapping methods through the Dec 4 ReLPO paper and SpecFlow-RL author metadata. Narrowed the first estimand to the response to a provable mode-availability change. [Literature audit](LITERATURE/index.md)
- Implemented exact procedural beam families and an inference harness with explicit synthetic and native paths. Initialized a separate test environment in this project. [Reproduction](REPRODUCIBILITY.md)
- Verified 21 tests and the 64-slot synthetic run, including partial export and resume. Cross-checked the legacy paired intervals. [CPU report](EXPERIMENTS/mock-beam-v1/report.md) · [Legacy audit](../legacy/README.md)
- Staged an audited private notebook and ran the local supervisor preflight. The local runtime lacked CUDA and the previous Kaggle job remained queued. [GPU smoke status](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)
