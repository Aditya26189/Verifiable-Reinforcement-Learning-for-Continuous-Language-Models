# Coloring calibration status

**Reference partial and accessibility gate unmet. Native Sigma staged.** The local `Qwen2.5-0.5B-Instruct` reference returned 28 of 36 scheduled generations. The CPU time guard stopped before another slot after 570.711 seconds of recorded draw time. All 18 easy draws and 10 intermediate draws completed. All eight missing slots are second draws on intermediate tasks. [Frozen protocol](protocol.md) · [Solver certificates](freeze.json)

| Metric | Easy | Intermediate | Total |
| --- | ---: | ---: | ---: |
| Saved and regraded | 18/18 | 10/18 | 28/36 |
| Bare-array format failures | 18 | 10 | 28 |
| Strict passes | 0 | 0 | 0 |

The reference reached the 64-token generation cap on 22/28 saved draws. None of the saved responses starts with a bare array. Some begin with explanatory prose and repeat the constraints. Others use fenced output with quoted numbers or incorrect lengths. For example, the first easy family's switch response was a fenced array containing `"2"`, `"3"` and `"5"` for a six-vertex graph with three available colors. The gate requires at least nine easy passes, so completing the missing intermediate draws cannot change it. The short checkpoint's performance on the exact prompt is a format and token-budget result. Graph-solving competence for this model and Sigma remains unresolved.

The local run used FP32, four CPU threads, Torch 2.9.1+cpu and Transformers 5.8.0. Preparation took 30.469 seconds. Median warm elapsed time was 22.327 seconds per draw. The run used zero GPU-hours and incurred zero compute spend. The first attempted launch failed before loading weights because of an incomplete config digest transcription. Commit `4bd3e9b` corrected it while preserving the tasks, prompts, model revision, seeds, settings and gates. The successful generation receipt records source commit `b50e6b0`. [Compute ledger](../../BUDGET.md)

Independent verification reproduced all 28 grading verdicts, rendered prompts, prompt IDs and raw and scored decodes from the saved tokens. The local archive `runs/coloring-calibration-reference-v1.zip` has 33 verified manifest entries and retains the full raw text and IDs. [Archive hash and verification](../../EVIDENCE.md)

## Decision

Keep the native 36-slot Sigma protocol staged and the mechanistic gate closed. The next competence check should use a modestly stronger reference with the same raw task text under a separately identified runtime, such as pinned Qwen2.5-1.5B-Instruct in FP16 on an authorized T4. If the reference still fails mostly on format, design a new development prompt using a separate worked example, freeze the change and preserve this first attempt. Retain the exact solver and the original graph constraints. Keep confirmation families disjoint from all data used to choose settings. [Reference model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct)

All 18 native Sigma prompts fit the pinned tokenizer context, at 133–153 input tokens. The calibration uses two full 32-token native blocks per draw. It requires a compatible free BF16 device and a primed snapshot. No such device was locally available. The EOS candidate stays outside the calibration until native prefix parity and synchronized timing have been measured. [Native protocol](protocol.md) · [EOS audit](eos-audit.md)

## Exact uniform baseline

Fix the three anchored colors and draw each remaining color independently and uniformly from the three labels. All guesses under this baseline satisfy the output schema. Every feasible canonical partition has one assignment in the anchored sample space. Divide the number of feasible partitions by 27 for easy graphs and by 81 for intermediate graphs. The pooled column weights all 12 scheduled draws per variant equally.

| Variant | Easy | Intermediate | Pooled |
| --- | ---: | ---: | ---: |
| Base | 4/27 | 2/27 | **1/9** |
| Switch | 2/27 | 2/81 | **4/81** |
| Sham | 4/27 | 2/27 | **1/9** |

The full 36-draw schedule has an expected `88/27` strict passes under uniform guessing. The 12 base draws have an expected `20/27` instances of a correct base assignment that the switch invalidates. The exact verifier reproduced all nine rates by checking every one of the 972 anchored assignments across the 18 graphs. Reproduce the certificate-based calculation with `calibrate.py baseline`. [Frozen solution sets](freeze.json)

## Qwen2.5-1.5B on T4, original prompts

The FP16 worker loaded the pinned checkpoint. The first draw failed at `torch.multinomial` with invalid probabilities, leaving zero saved slots. The archive has three verified entries. The FP32 recovery completed all 36 draws and returned 40 verified archive entries. It used the same checkpoint, graph prompts, seeds and 64-token cap. [Runtime freeze and failure record](reference-t4.md) · [Archive hashes](../../EVIDENCE.md)

| Outcome on the FP32 reference | Easy | Intermediate | Total |
| --- | ---: | ---: | ---: |
| Completed draws | 18/18 | 18/18 | 36/36 |
| Strict passes | 0/18 | 0/18 | 0/36 |
| Format failures | 18/18 | 18/18 | 36/36 |
| Invalidated correct base draws | 0 | 0 | 0 |

All 36 answers used a Markdown fence. A representative output was a fenced `[1, 2, 3, 1, 2, 3]` on `color-easy-01-base`, draw zero. Thirty-two had a complete standalone fenced array, and two reached the output cap without EOS. Stripping the fence for diagnosis yielded six exact passes in 16 easy arrays and zero in 16 intermediate arrays. That diagnostic left the strict verdicts unchanged and motivates the one frozen worked-example revision. [Worked-example protocol](reference-t4.md#one-worked-example-revision)

The FP32 run measured 1.029 s median end-to-end and 1.027 s median CUDA generation latency, with 40.598 s total draw time and 6.219 GB peak allocated model-process VRAM. The notebook worker took 121.888 s including setup. Kaggle allocated two T4s, with inference on `cuda:0`. The account reported 136.914 s and 139.553 s of quota consumption for the FP16 and FP32 allocations, respectively, and disabled paid scaling. [Budget ledger](../../BUDGET.md)
