# ADR-0002 — Verify feasibility response before post-training

Accepted 2026-12-08.

The pinned 3B Instruct checkpoint lacks AR weights. The speculative release is a different checkpoint. Cross-model AR would add training-history and tokenizer confounds. Existing work already reports continuous-language RL, Sigma post-training artifacts, and latent-to-token credit assignment.

Use the official diffusion recipe for the first GPU smoke. Defer the AR decision to a measured diagnostic freeze. A within-checkpoint comparison of two reviewed diffusion presets can isolate an inference recipe change. An independently pinned AR baseline is an optional cross-model reference once throughput and quota are known.

Generate new beam families from public physics and the exact enumerator. Pair two mass caps per family and retain a sham stratum whose feasible set stays fixed. Every pair stays in one split. Match samples and report timing before planning a separate matched-time panel. This choice costs one domain at G1 and leaves cross-domain transfer open. Revisit after hardware smoke or a sufficiently compatible verified second checkpoint. [Static source audit](../LITERATURE/sigma-capabilities.md) · [Closest prior work](../LITERATURE/index.md)
