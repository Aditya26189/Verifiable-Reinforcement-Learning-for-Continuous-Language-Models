# Compute ledger

| Item | Initial allowance | Used in Sigma | Remaining |
| --- | ---: | ---: | ---: |
| Inference feasibility and diagnosis | 10 GPU-hours | 0 | 10 GPU-hours |
| First native smoke, included above | At most 1 GPU-hour | 0 | At most 1 GPU-hour |
| Paid compute | USD 0 | USD 0 | USD 0 |
| Post-training | No allocation | 0 | Await G3 and authorization |

The researcher approved the one-GPU-hour G2 smoke. The legacy job completed before Sigma was submitted on 9 December 2026 IST. Kaggle reported 13.25 GPU hours remaining both before and after the v1 failure. This is zero measurable debit at the displayed precision. Version 1 reported the CPU image and ended before loading the model. Its notebook log spans 26.195 s of platform wall time.

The v2 single-L4 request had a 3300 s platform cap. Kaggle acknowledged cancellation by 12:31 IST on 9 December and returned no runtime receipt. The latest quota still showed 13.25 GPU hours remaining. Any next allocation is capped at 3300 s, leaving 300 s within the cumulative smoke ceiling for prior failed setup and platform accounting. Account quota, actual allocation, cold load and per-task CUDA time are recorded separately.
