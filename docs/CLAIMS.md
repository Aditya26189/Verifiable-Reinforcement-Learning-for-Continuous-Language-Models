# Claim register

| Claim | Status | Evidence and limit |
| --- | --- | --- |
| Pinned Sigma 3B Instruct uses 16D latent embeddings and blockwise diffusion. | OBSERVED, static | Review of the pinned files. GPU behavior awaits smoke. [Source audit](LITERATURE/sigma-capabilities.md) |
| The pinned Instruct release provides a native same-checkpoint AR-only control. | CONTRADICTED | The causal clean prefix supplies cache states and the checkpoint has no learned AR readout. [Source audit](LITERATURE/sigma-capabilities.md) |
| The ten distilled Sigma exports ship a separate AR readout. | OBSERVED, static | Pinned indexes and representative BF16 shard headers show the tensors. NVIDIA reports greedy AR results, and the published Hugging Face speculative path always drafts with diffusion. A verified standalone stochastic comparison remains open. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) |
| Verified-reward post-training in continuous language models is an open first. | CONTRADICTED | CEDR, continuous-flow critics, and public SpecFlow-RL artifact metadata overlap the broad claim. [Competing work](LITERATURE/index.md) |
| A strict mode-availability intervention can reveal a model's failure to switch material. | PROPOSED | Exact mass-cap pairs and sham controls permit a direct test. Real generated outputs are pending. [Decision](DECISIONS/ADR-0002-sigma-comparison.md) |
| The historical Stage B archive fully covers its frozen schedule. | OBSERVED | Exact regrading reproduced all 2,400 verdicts, all material selections and all 27 strict-pass contrasts. [Legacy closure](../legacy/CLOSURE.md) |
| The v4_s5 checkpoint concentrated on titanium when it was infeasible. | OBSERVED | 156/160 titanium choices and 0/160 strict passes. Both primary held-out contrasts are negative. The evidence is checkpoint-specific, with mixed results for v4_s4 overall. [Legacy closure](../legacy/CLOSURE.md) |
| A trajectory objective will improve strict pass or mode coverage. | UNKNOWN | Choose a method only after a complete diagnostic and validate independently under matched budgets. |
