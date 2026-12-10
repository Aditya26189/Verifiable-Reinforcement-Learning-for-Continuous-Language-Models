# Compute ledger

| Item | Initial allowance | Used | Remaining |
| --- | ---: | ---: | ---: |
| Inference feasibility and diagnosis | 10 GPU-hours | 0.68 GPU-hours reserved in the ledger | 9.32 GPU-hours |
| First native smoke, included above | At most 1 GPU-hour | 657.847 s of bounded Runpod allocation time | G2 closed |
| Paid Runpod G2 | Up to USD 1 for one smoke | USD 0.25155 observed account debit | G2 closed |
| G2.5 baseline calibration | One 22-minute allocation, up to USD 1 | 870.328 s to verified teardown, USD 0.52928 observed debit | Allocation closed |
| Coloring T4 reference | Sequential free jobs, 20 minutes per allocation | 407.277 s of account quota, 0.23 GPU-hours reserved, USD 0 | Reference cycle closed |
| Native coloring pilot | One compatible free device, up to 20 minutes if available | 0 GPU-hours, USD 0 | 10-minute native inference cap |
| Post-training | No allocation | 0 | Await G3 and authorization |

The researcher approved the one-GPU-hour G2 smoke. The legacy job completed before Sigma was submitted on 9 December 2026 IST. Kaggle reported 13.25 GPU hours remaining both before and after the v1 failure. This is zero measurable debit at the displayed precision. Version 1 reported the CPU image and ended before loading the model. Its notebook log spans 26.195 s of platform wall time.

The v2 single-L4 request had a 3300 s platform cap. Kaggle acknowledged cancellation by 12:31 IST on 9 December and returned no runtime receipt. The latest quota still showed 13.25 GPU hours remaining.

The researcher authorized one Runpod G2 run up to USD 1. The two A40 setup allocations took 176.050 s and 133.522 s from provider start to verified termination. The A100 took 348.274 s under its 1320 s cap. These intervals include startup and are upper bounds on allocated wall time. The successful supervisor recorded 168.532 s including weight setup and export, with 102.663 s of synchronized wall time across beam generations. The final Runpod account check found no project Pods. The observed debit was USD 0.25155. [Smoke evidence](EXPERIMENTS/sigma-instruct-smoke-v1/report.md)

G2.5 projected 409 s for 64 beam generations from G2 timing. The actual median was 12.077 s on this A100. The frozen 720 s inference limit interrupted the run after 56 slots. The Pod started at 10:56:48 IST and teardown was verified at 11:11:19 IST on 10 December 2026. The observed debit after teardown was USD 0.52928 at 11:13:10 IST. The provider's itemized Pod ledger had yet to post a record at that check. Reserve 0.25 GPU-hours for this allocation, rounded up from elapsed time. [Calibration report](EXPERIMENTS/sigma-g25-calibration-v1/report.md)

The 0.5B coloring reference used local CPU with 30.469 s of preparation and 570.711 s across 28 saved draws. The 1.5B reference used three sequential free T4 allocations for one model, including the FP16 failure and both completed FP32 runs. Kaggle quota usage increased by 136.914 s, 139.553 s and 130.810 s, respectively. Count two allocated devices per session to reserve 814.554 allocated GPU-seconds, rounded up to 0.23 GPU-hours. The final account had zero GPU quota reserved, about 13 h 8 min of free quota left and paid scaling disabled. [T4 evidence](EXPERIMENTS/sigma-coloring-calibration-v1/report.md)

For 36 native Sigma draws, budget 230–435 seconds at the previously measured medians for longer draws. This is a provisional planning range. Hardware setup and export fit within the proposed 20-minute allocation only with a primed snapshot and runtime. [Coloring protocol](EXPERIMENTS/sigma-coloring-calibration-v1/protocol.md)
