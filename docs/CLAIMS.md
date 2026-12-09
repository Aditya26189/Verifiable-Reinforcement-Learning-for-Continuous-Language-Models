# Claim register

| Claim | Status | Evidence and limit |
| --- | --- | --- |
| Pinned Sigma 3B Instruct uses 16D latent embeddings and blockwise diffusion. | OBSERVED, static | Review of the pinned files. [Source audit](LITERATURE/sigma-capabilities.md) |
| The pinned Sigma Instruct run loads and generates natively in BF16 on the tested A100 stack. | OBSERVED | All 16 scheduled generations independently regraded, with exact raw-token repeat on the arithmetic probe. The fixture had 0/16 exact passes. [Native smoke](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| The G2 beam fixture's format failures were present in the generated text. | OBSERVED | The pinned tokenizer reproduced all 16 prompts and responses. No raw response contained the tags. Adding only the wrapper yielded 16/16 parses and zero feasible designs. [CPU audit](EXPERIMENTS/sigma-g25-calibration-v1/report.md) |
| Removing aluminum from the feasible set is possible under the same beam physics. | OBSERVED, exact solver | Three frozen calibration families have titanium-only tightened cases. The model's response is unmeasured. [Panel certificates](EXPERIMENTS/sigma-g25-calibration-v1/panel-audit.json) |
| The pinned Instruct release provides a native same-checkpoint AR-only control. | CONTRADICTED | The causal clean prefix supplies cache states and the checkpoint has no learned AR readout. [Source audit](LITERATURE/sigma-capabilities.md) |
| The ten distilled Sigma exports ship a separate AR readout. | OBSERVED, static | Pinned indexes and representative BF16 shard headers show the tensors. NVIDIA reports greedy AR results, and the published Hugging Face speculative path always drafts with diffusion. A verified standalone stochastic comparison remains open. [Checkpoint audit](LITERATURE/sigma-checkpoint-audit.md) |
| Verified-reward post-training in continuous language models is an open first. | CONTRADICTED | CEDR, continuous-flow critics, and public SpecFlow-RL artifact metadata overlap the broad claim. [Competing work](LITERATURE/index.md) |
| A strict mode-availability intervention can reveal a model's failure to switch material. | PROPOSED | Exact mass-cap pairs and sham controls permit a direct test. The smoke yielded no eligible recovery pairs. [Decision](DECISIONS/ADR-0002-sigma-comparison.md) · [Native smoke](EXPERIMENTS/sigma-instruct-smoke-v1/report.md) |
| The historical Stage B archive fully covers its frozen schedule. | OBSERVED | Exact regrading reproduced all 2,400 verdicts, all material selections and all 27 strict-pass contrasts. [Legacy closure](../legacy/CLOSURE.md) |
| The v4_s5 checkpoint concentrated on titanium when it was infeasible. | OBSERVED | 156/160 titanium choices and 0/160 strict passes. The fixed-checkpoint comparisons below define the scope. [Legacy closure](../legacy/CLOSURE.md) |
| Partial-credit shaping caused the v4_s5 effect. | UNKNOWN | A causal training contrast would require matched checkpoints and replicated training seeds. The baseline here is reconstructed, and v4_s4 lacks a seed-matched historical SFT. [Legacy limitations](../legacy/CLOSURE.md#interpretation) |
| A trajectory objective will improve strict pass or mode coverage. | UNKNOWN | Choose a method only after a complete diagnostic and validate independently under matched budgets. |

## Frozen legacy results

All 2,400 verdicts, material selections and 27 strict-pass contrasts reproduced. On the 80 titanium-infeasible tasks, the reconstructed SFT, v4_s4 and v4_s5 passed 8/160, 7/160 and 0/160. Titanium selections were 59/160, 86/160 and 156/160. The primary v4_s5 differences were −5.000 pp [−8.750, −1.875] versus reconstructed SFT and −4.375 pp [−8.125, −1.250] versus v4_s4. The 95% pointwise intervals quantify paired task uncertainty conditional on those fixed checkpoints.

Overall passes were 53/800, 80/800 and 38/800. The v4_s5 comparison with reconstructed SFT was −1.875 pp [−4.000, +0.250], and v4_s4 improved overall by +3.375 pp [+0.875, +6.000]. The four boundary count differences yielded 35 additional exact aluminum designs with identical feasible-mode sets and verdicts. The closure report preserves the full ID, OOD and subgroup table. [Legacy closure](../legacy/CLOSURE.md)
