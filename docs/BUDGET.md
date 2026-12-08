# Compute ledger

| Item | Initial allowance | Used in Sigma | Remaining |
| --- | ---: | ---: | ---: |
| Inference feasibility and diagnosis | 10 GPU-hours | 0 | 10 GPU-hours |
| First native smoke, included above | At most 1 GPU-hour | 0 | At most 1 GPU-hour |
| Paid compute | USD 0 | USD 0 | USD 0 |
| Post-training | No allocation | 0 | Await G3 and authorization |

No Sigma job has started. Runtime probes here used CPU. The account reported 13.57 free Kaggle GPU hours remaining on 2026-12-08. That figure describes the account and does not establish L4 access. The older completion watcher is accounted for separately.

The runner records elapsed allocation for its own launch and reserves time for exporting incomplete evidence. Add platform startup time and any failed allocation in the ledger before scheduling another run. Sigma wall time by task, GPU memory, and the cost of a full panel are pending real smoke measurements.
