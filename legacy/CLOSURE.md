# Verifier-RL held-out closure

Regraded on 9 December 2026 IST. The frozen archive contains **400 held-out tasks, three checkpoints and two draws per checkpoint and task**. The audit matched all 2,400 schedule keys and exact verdicts, all parsed material selections, and all 27 archived strict-pass contrasts. [Archive provenance and reproduction](README.md)

## Primary result

The frozen primary subgroup contains 80 titanium-infeasible tasks, 48 ID and 32 OOD. Here v4_s5 passed **0/160** and selected titanium in **156/160 (97.5%)**. All 160 responses parsed. The four aluminum selections also failed strict verification.

| Checkpoint contrast | Strict-pass difference | 95% paired interval |
| --- | ---: | ---: |
| v4_s5 − reconstructed SFT | −5.000 pp | [−8.750, −1.875] |
| v4_s5 − v4_s4 | −4.375 pp | [−8.125, −1.250] |

Intervals are pointwise percentiles from 10,000 split-stratified paired task resamples, with both draws kept together. The audit used NumPy generator seed 20261126 and the frozen analysis order of scope, subgroup, then split. Both intervals reproduced to numerical precision.

## Accuracy and material selection

| Population | Draws per checkpoint | Reconstructed SFT | v4_s4 | v4_s5 |
| --- | ---: | ---: | ---: | ---: |
| All tasks | 800 | 53 (6.625%) | 80 (10.000%) | 38 (4.750%) |
| ID | 400 | 49 (12.25%) | 55 (13.75%) | 32 (8.00%) |
| OOD | 400 | 4 (1.00%) | 25 (6.25%) | 6 (1.50%) |
| Titanium feasible | 640 | 45 (7.03%) | 73 (11.41%) | 38 (5.94%) |
| Titanium infeasible | 160 | 8 (5.00%) | 7 (4.38%) | 0 (0.00%) |

At least one of the two draws passed on 47/400, 68/400, and 33/400 tasks, respectively. On the titanium-infeasible tasks those counts were 7/80, 6/80, and 0/80.

| Checkpoint | Overall Al / Ti / other / unextractable, out of 800 | Ti on Ti-infeasible tasks, out of 160 | Selections of any infeasible material, out of 800 |
| --- | ---: | ---: | ---: |
| Reconstructed SFT | 485 / 301 / 2 / 12 | 59 (36.88%) | 145 (18.13%) |
| v4_s4 | 365 / 425 / 0 / 10 | 86 (53.75%) | 144 (18.00%) |
| v4_s5 | 14 / 777 / 0 / 9 | 156 (97.50%) | 160 (20.00%) |

The two selections of other material were Steel-A36. Infeasible-material rates use all scheduled draws and count only extractable choices the oracle rules out.

## Interpretation

The frozen test supports harmful concentration for **v4_s5 on tasks where titanium is unavailable**. Across the full panel, v4_s5 minus reconstructed SFT was −1.875 pp [−4.000, +0.250]. v4_s4 exceeded the reconstructed SFT by +3.375 pp [+0.875, +6.000] overall and had an imprecise −0.625 pp [−6.250, +4.375] difference in the titanium-infeasible subgroup. The broad claim that both RL checkpoints harmed accuracy is unsupported.

These are checkpoint-level associations. SFT is a reconstruction, v4_s4 lacks a matched historical SFT, and the intervals capture task rather than training-seed variation. The OOD panel shifts parameters under the same synthetic beam physics. That restricts the conclusion to this benchmark and these checkpoint comparisons.

The exact grid enumerator added 35 aluminum designs on four OOD tasks at the inclusive (L/h=5) boundary. The frozen floating-point expression evaluated that ratio as 4.999999999999999 for those heights. The difference changed zero feasible-material sets, subgroup memberships or archived verdicts. The frozen archive remains the source for this comparison. The result motivates an exact constraint-switch test in Sigma independently of the legacy training hypothesis.
