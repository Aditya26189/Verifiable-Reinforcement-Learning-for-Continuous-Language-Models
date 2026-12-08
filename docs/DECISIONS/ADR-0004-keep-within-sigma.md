# ADR-0004 — Keep the first diagnostic within the Instruct checkpoint

Accepted 9 December 2026 IST.

The distilled family contains trained AR weights, and the shared public interface uses them for greedy verification while also running diffusion drafts. A pure AR path on a distilled checkpoint would need a separate validation. External AR would add training-history, architecture and tokenizer differences.

Keep the frozen G2 Instruct smoke and use a within-Instruct comparison for the first G3 panel. This tests inference settings while holding learned weights fixed. It defers architecture-effect claims and spends the first allocation validating a single checkpoint. Revisit the same-weight AR comparison after a pure causal path has demonstrated logit, cache and generation parity. [Checkpoint audit](../LITERATURE/sigma-checkpoint-audit.md) · [G3 template](../EXPERIMENTS/sigma-development-diagnostic/protocol-template.md)
