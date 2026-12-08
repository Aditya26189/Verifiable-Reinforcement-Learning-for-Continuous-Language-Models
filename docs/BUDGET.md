# Compute ledger

| Item | Initial allowance | Used in Sigma | Remaining |
| --- | ---: | ---: | ---: |
| Inference feasibility and diagnosis | 10 GPU-hours | 0 | 10 GPU-hours |
| First native smoke, included above | At most 1 GPU-hour | 0 | At most 1 GPU-hour |
| Paid compute | USD 0 | USD 0 | USD 0 |
| Post-training | No allocation | 0 | Await G3 and authorization |

The researcher approved the staged one-GPU-hour G2 smoke on 9 December 2026 IST. Sigma has consumed zero GPU allocation. On the same date the Kaggle account reported 13.57 free GPU hours remaining and the existing Verifier-RL job still occupied the single-job queue. The account quota measures remaining hours, while L4 availability is a separate platform condition.

The runner records elapsed allocation for its own launch and reserves time for exporting incomplete evidence. Add platform startup time and any failed allocation in the ledger before scheduling another run. Sigma wall time by task, GPU memory, and the cost of a full panel are pending real smoke measurements.
