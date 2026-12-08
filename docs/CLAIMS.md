# Claim register

| Claim | Status | Evidence and limit |
| --- | --- | --- |
| Pinned Sigma 3B Instruct uses 16D latent embeddings and blockwise diffusion. | OBSERVED, static | Review of the pinned files. GPU behavior awaits smoke. [Source audit](LITERATURE/sigma-capabilities.md) |
| The pinned Instruct release provides a native same-checkpoint AR-only control. | CONTRADICTED | The causal clean prefix supplies cache states and the checkpoint has no learned AR readout. [Source audit](LITERATURE/sigma-capabilities.md) |
| Verified-reward post-training in continuous language models is an open first. | CONTRADICTED | CEDR, continuous-flow critics, and public SpecFlow-RL artifact metadata overlap the broad claim. [Competing work](LITERATURE/index.md) |
| A strict mode-availability intervention can reveal a model's failure to switch material. | PROPOSED | Exact mass-cap pairs and sham controls permit a direct test. Real generated outputs are pending. [Decision](DECISIONS/ADR-0002-sigma-comparison.md) |
| The historical Stage B archive fully covers its frozen schedule. | OBSERVED | 2,400 unique slots passed exact regrading with zero stored verdict mismatches. [Legacy evidence](../legacy/README.md) |
| A trajectory objective will improve strict pass or mode coverage. | UNKNOWN | Choose a method only after a complete diagnostic and validate independently under matched budgets. |
