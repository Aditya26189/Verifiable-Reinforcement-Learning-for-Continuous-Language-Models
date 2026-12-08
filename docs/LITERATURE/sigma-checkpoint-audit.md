# Sigma checkpoint and autoregressive readout audit

Audited 9 December 2026 IST. I matched NVIDIA's 14-model collection to its Hub API and inspected each immutable configuration, weight index and modeling source. The four base and Instruct exports contain only the diffusion readout. Each of the eight few-step exports and both self-speculative exports includes `ar_head.weight` and sets `include_ar_head=true`. [Official NVIDIA collection](https://huggingface.co/collections/nvidia/nemotron-labs-sigma)

| Checkpoint suffix after `nvidia/Nemotron-Labs-Sigma-` | Pinned revision | Indexed AR readout |
| --- | --- | --- |
| `3B` | `a1ce62ecb9fcc25e5cfba7eff81e3e6ee5173ebd` | absent |
| `3B-instruct` | `82ec3a7ae90ae4b9d50311ae9cc055202b7d0f30` | absent |
| `8B` | `1ce07d33fb6af06b6d2bf8a60decd360f114caa8` | absent |
| `8B-instruct` | `cd032e1bb5e3890d285b0e30ea189ebd1f889f12` | absent |
| `distill-3B-nfe2` | `851fe8c57132f57efd2c90e9f0c787558cb47eeb` | present |
| `distill-3B-nfe4` | `c57bed9b80e3630c8f11f7c6e0df80884e9279b3` | present |
| `distill-3B-nfe8` | `7aba5fd3190b026e21ac7864d27010ac2b4590cd` | present |
| `distill-3B-nfe16` | `82add3b03306c79a5c339a51a8534abd3c96ab37` | present |
| `distill-8B-nfe2` | `22b79cc558b90af79c259b811a56f28ee52addb3` | present |
| `distill-8B-nfe4` | `a0d7c889d6087e293857748b5a18c7ce37ed2f10` | present |
| `distill-8B-nfe8` | `f97bbf6d2d333296241a5587cb03568f6a0e944a` | present |
| `distill-8B-nfe16` | `46fc66b26da987151c54697630c33d3ff4b8b4f9` | present |
| `distill-spec-3B` | `a940bf298d9e3a9674b418a73a14c2447061b5a6` | present |
| `distill-spec-8B` | `2127d610bf64316807d120420025f1fdd2db78ae` | present |

I checked the actual released shard headers with two bounded HTTP range reads. The first eight bytes give the little-endian header length and the next range contains the tensor descriptors. Instruct 3B contained only the BF16 diffusion head in its final shard. Both 3B distilled representatives, NFE4 and self-speculative, contained both BF16 heads of shape `[131072, 3072]` in shard 2. The 8B self-speculative shard 4 contained both BF16 heads of shape `[131072, 4096]`. Identical 3B distilled header layouts establish tensor presence and shape. The headers do not establish equality of the parameter values. [3B Instruct index](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-3B-instruct/blob/82ec3a7ae90ae4b9d50311ae9cc055202b7d0f30/model.safetensors.index.json) · [Distilled 3B NFE4 index](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-distill-3B-nfe4/blob/c57bed9b80e3630c8f11f7c6e0df80884e9279b3/model.safetensors.index.json) · [Self-speculative 3B index](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-distill-spec-3B/blob/a940bf298d9e3a9674b418a73a14c2447061b5a6/model.safetensors.index.json)

## Trained tensors and available decoding paths

NVIDIA documents next-token cross-entropy on a distinct causal readout in §3.2.2 and reports same-checkpoint greedy AR baselines for the distilled and speculative models in Appendix H. These are evidence about trained AR readouts. NVIDIA measured those paths with its serving setup, including BF16 near-tie caveats. The local audit inspected public files and metadata. [Technical report §§3.2.2, 6 and Appendix H](https://arxiv.org/html/2610.02665v2)

The 14 released modeling files share SHA-256 `6307a1ff5904237629401e5abaa27b2a9fd21cffb7a86cffe0c7e39eafd048e3`. The model's `forward()` raises, and `generate()` always follows diffusion. In `generate_speculative()` the clean causal encoder feeds the saved AR head, but every round requires at least one denoiser call. The path has greedy AR output semantics and a speculative execution cost. The published Hugging Face interface and the official source material located in this audit supply no ready standalone stochastic AR sampler. [Pinned model API](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-distill-spec-3B/blob/a940bf298d9e3a9674b418a73a14c2447061b5a6/modeling_nemotron_labs_sigma.py#L1001) · [Pinned model card](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-distill-spec-3B/blob/a940bf298d9e3a9674b418a73a14c2447061b5a6/README.md)

Keep G2 and the first G3 diagnostic on the pinned Instruct model. A later same-weight test could use the 3B NFE4 variant if a pure causal path can be verified against its saved AR readout. Acceptance would require matching next-token logits with and without cache, greedy parity with speculative output under matched settings, zero denoiser calls in the AR arm, and separately calibrated stochastic AR sampling. This would compare head and decoding choices on a shared trained backbone. An external AR checkpoint can supply a system baseline, with pretraining, architecture, tokenizer and post-training all confounded. [Decision](../DECISIONS/ADR-0004-keep-within-sigma.md)
