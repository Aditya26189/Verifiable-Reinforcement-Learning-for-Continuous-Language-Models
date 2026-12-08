# Researcher learning notes

## Continuous generation

The checkpoint embeds a token as 16 continuous coordinates for denoising. Each Gaussian block starts conditioned on previously committed text. The network uses the conditional estimate for self-conditioning, a guided estimate for the latent update, and a conditional head for final token readout. Under the card's DDIM recipe, seed changes affect initial noise while the transition is deterministic conditional on its state. Running the same draw twice tests device-level reproducibility. [Pinned source and native settings](LITERATURE/sigma-capabilities.md)

A Gaussian transition density applies only to stochastic steps with defined, positive covariance conditional on stored state. For fixed diagonal scale, summing the Gaussian log density over realized latent coordinates gives the log density of that transition. A token likelihood would integrate the probability of every latent trajectory that decodes to the token sequence. Distinct paths may decode to the same answer. A differentiable reward surrogate needs independent calibration because the exact verifier scores discrete tokens.

## Exact paired experiments

For task-level (n) independent draws with (c) successes, the fraction of (k)-subsets containing a success is (1-\binom{n-c}{k}/\binom{n}{k}). This is the implemented pass@k estimator. If (c_m) correct draws use mode (m), the number of ordered correct pairs of distinct modes is (c(c-1)-\sum_m c_m(c_m-1)). Divide by (c(c-1)) for conditional diversity or by (n(n-1)) for unconditional correct-pair probability. A single feasible material fixes diversity at zero where two correct answers exist. Correctness and switching under a constraint still matter for that task.

For a base and tightened task, regrade the base answer on tightened physics before inspecting the new answer. Keep the invalidated-correct count as the denominator for recovery. The sample indices define an independent-draw pairing across tasks. The paired bootstrap operates at the beam-family level and preserves related mass changes. Pointwise intervals quantify task-family variation and do not quantify training replicate variation.

Questions to reproduce independently include how to identify a viable width interval at fixed height, why Ti feasibility can change under a mass limit, what the two diversity denominators measure, and how to falsify a claim that latent steering improves verified switching. [Exact tests](../tests/test_tasks.py) · [Metric tests](../tests/test_metrics.py)
