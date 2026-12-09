# G3 inference diagnostic template

Drafted 9 December 2026 IST. G2 measured native latency and memory, with zero exact sizing successes. Complete the numerical freeze after G2.5 establishes baseline competence and a meaningful recovery denominator. The beam tasks are a controlled test of response to feasibility and a screen for a broader study of continuous generation. [Baseline calibration decision](../sigma-g25-calibration-v1/decision.md)

## Arms and data

Use the same pinned Sigma 3B Instruct, chat template, single GPU, effective context, output cap and verifier. The candidate reference is its official DDIM-32 recipe. The candidate comparison is the card's DDIM-16 recipe, a joint change in steps and score temperature. A later single-factor test would hold one of these fixed. [Sampler audit](../../LITERATURE/sigma-capabilities.md) · [Checkpoint decision](../../DECISIONS/ADR-0004-keep-within-sigma.md)

Hold force, length, safety factor and deflection limit fixed within each family and change only the mass cap. The solver requires integer `b,h` in 5–200 mm, `1/4 ≤ b/h ≤ 4`, and `L/h ≥ 5`. In SI units it checks `6FL/(bh²) ≤ yield/SF` and `4FL³/(Ebh³) ≤ d_max` at both nominal and 1.05 load, and `ρbhL ≤ m_max`. Certify material feasibility by exact rational enumeration. For a switch pair, the base feasible set contains aluminum and titanium, and the tightened set contains only aluminum. For a sham pair, both sets are identical and contain multiple modes. Compare relative cap changes and feasible-design counts between strata with the solver before outcomes. Residual imbalance limits the sham comparison.

Use disjoint family-level calibration and development panels. Keep feasible modes, references and strata out of the prompts. Freeze the task IDs, raw input hashes and draw order before inference. Derive each independent seed from the master seed and canonical `(arm, task, draw)` key via SHA-256. Pair by physical family for inference. Retain all model outputs, including malformed answers and truncations, in the scheduled denominator.

## Estimands and controls

**Primary contrast.** The equal-draw, task-macro difference in strict pass@1 between the comparison and reference recipes on tightened switch tasks, in percentage points. Report the same effect for all tasks, including base and sham, to show any cost to overall competence. Strict success requires a parsed answer, admissible integer design, and exact verifier pass.

**Mechanism check.** Within each arm and family, take the difference in unconditional titanium choice between base and tightened prompts. Compare the average drop in switch families against the average drop in sham families. Report parse and extractable-choice rates, viable-material choice and sizing success given viable choice alongside it. Regrade base outputs on the tightened constraint and report how often an independent tightened draw succeeds among pairs where a formerly correct design becomes invalid. Keep that conditional analysis secondary because its denominator depends on the arm.

**Breadth and uncertainty.** Report pass@k at supported sample counts, distinct correct modes, and unconditional and conditional correct-pair diversity. A one-mode task has no opportunity for two distinct correct modes, so use multi-mode strata to interpret breadth. Bootstrap matched physical families within the switch and sham strata with 10,000 draws and seed 20261208. Keep each family's prompts and both arms together. Report pointwise intervals, family counts and conditional-diversity eligibility. Label secondary and time-matched analyses descriptive and flag degenerate intervals from sparse success.

## Equal time and the freeze

Use one prespecified common warm wall-clock allowance `T` per task and recipe, chosen from G2 and separate calibration measurements. Charge synchronized generation time including prompt preparation, cache work, and any output beyond EOS or at the token cap. Report cold load, verifier time and actual forward counts separately. Define success by `T` as any strict pass among outputs completed by the deadline in their prescheduled order. Use measured ordered prefixes so a late or slow generation consumes its budget. Preschedule enough draws for a time-limited comparison. If an arm reaches its recorded draw cap before the time limit without a pass, flag that task as right-censored and bound the paired difference or label the comparison sample-capped. Keep all task families represented and report uncompleted slots and runtime failures separately.

After the calibration decision, record the exact model revision and settings, hardware and runtime fingerprint, new family roster and hashes, draws per task, `T`, warm-up and export budgets, and stop rule. Choose the largest complete balanced panel the remaining part of the ten GPU-hour ceiling can support using conservative measured seconds per draw and explicit reserve for setup and export. The 32-task preview supplies a candidate shape. G3 sample sizes and time cutoffs remain open.

## Decision rules

| Outcome | Decision |
| --- | --- |
| Complete panel, meaningful accuracy gain of at least 3 pp on the primary contrast with a positive lower interval, and preserved overall competence | Isolate the sampler factor on fresh families and plan an exact second domain. |
| Similar strict accuracy with a measurable time or correct-mode benefit at the predeclared operating point | Report an inference trade-off. Check the switching and sham responses before proposing a mechanism. Set the allowable accuracy loss using calibration before the freeze. |
| Interval spans a meaningful gain and loss, few correct draws, incomplete timing panel or response dominated by parse changes | Mark inconclusive. Repair measurement or narrow the question on a fresh panel within budget. |
| Precise null or harm, or reliable infeasibility of completing the panel within the cap | Report it and close this comparison. |

Treat the screening threshold as a relevance floor. Transfer requires fresh samples and a second task domain. The current execution authorization covers the G2 inference smoke.

## Mechanistic trace after native validation

The pinned sampler passes the current 16D block state and noise level to `_denoise_block` and receives conditional vocabulary logits, the guided update estimate, the conditional self-conditioning mean and the evaluation count. The logits include the analytic output prior, which is applied after the bare diffusion-head module returns. Tokens are committed only at the final readout. A read-only wrapper around this method could capture a few fixed checkpoints per block and return the original tensors untouched. [Pinned sampler source](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-3B-instruct/blob/82ec3a7ae90ae4b9d50311ae9cc055202b7d0f30/modeling_nemotron_labs_sigma.py#L683)

After G2, start with a few predeclared prompt-seed pairs. Compare repeated uninstrumented draws and matched traced draws for exact raw token IDs, stop behavior, RNG consumption and forward counts. Measure trace overhead separately. Only then compare intermediate argmax decodes and selected logit margins at early, middle and final steps. Decode with the prefix committed at that point, record unreadable or ambiguous material choices, and apply the same extraction rule to switch and sham pairs. Test whether precommitment stability or changes predict exact correctness and feasibility response on separate families. The intermediate readouts describe candidate text under evolving latents and an evolving prior. Calibration and any reasoning claim need independent evidence.
