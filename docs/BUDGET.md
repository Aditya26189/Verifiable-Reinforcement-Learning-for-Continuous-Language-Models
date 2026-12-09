# Compute ledger

| Item | Initial allowance | Used in Sigma | Remaining |
| --- | ---: | ---: | ---: |
| Inference feasibility and diagnosis | 10 GPU-hours | 0 | 10 GPU-hours |
| First native smoke, included above | At most 1 GPU-hour | 0 | At most 1 GPU-hour |
| Paid compute | USD 0 | USD 0 | USD 0 |
| Post-training | No allocation | 0 | Await G3 and authorization |

The researcher approved the one-GPU-hour G2 smoke. The legacy job completed before Sigma was submitted on 9 December 2026 IST. Kaggle reported 13.25 GPU hours remaining both before and after the v1 failure. This is zero measurable debit at the displayed precision. Version 1 reported the CPU image and ended before loading the model. Its notebook log spans 26.195 s of platform wall time.

The v2 single-L4 request has a 3300 s platform cap. This keeps a 300 s margin within the cumulative smoke ceiling for failed setup and platform accounting. At 12:02 IST on 9 December the account still showed 13.25 GPU hours remaining, with v2 queued and its actual device allocation pending. The same decimally rounded quota applies to both attempts. Account quota, actual allocation, cold load and per-task CUDA time will be recorded separately.
