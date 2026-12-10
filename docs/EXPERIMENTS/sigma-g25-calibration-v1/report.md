# Sigma baseline calibration status

**G2.5 partial, G3 HOLD.** The single Runpod A100 allocation on 10 December 2026 IST produced 56 of 64 scheduled draws. Local verification matched every frozen input and independently regraded all 56 archived generations. The frozen 720-second inference timeout interrupted one slot. Seven later slots had yet to start. All eight missing slots were second draws from two aluminum-removal families, four per arm. [Frozen protocol](protocol.md) · [Decision](decision.md)

On 10 December 2026 IST, a CPU preflight rendered all 32 frozen task–format prompts with the hash-verified tokenizer. The wrapped prompts used 294–296 input tokens and the bare JSON prompts used 289–291. All fit the frozen context limit with the 256-token generation budget. The staged Runpod loader and worker passed Bash syntax checks, and the transfer payload reconstructed the execution bundle byte-for-byte. [Frozen artifact hashes](frozen/artifacts.json)

## Verified calibration prefix

| Metric on returned draws | Wrapped instruction | Bare JSON instruction |
| --- | ---: | ---: |
| Completed and regraded | 28/32 | 28/32 |
| Complied with the requested format | 0/28 | 28/28 |
| Schema extractable by the shared evaluator | 28/28 | 28/28 |
| Dimension domain valid | 20/28 | 7/28 |
| Selected a feasible material | 24/28 | 24/28 |
| Exact physical passes | 0/28 | 0/28 |

Every saved response selected aluminum and a 50 mm width. Each arm selected infeasible aluminum on all four of its observed aluminum-removal tightened draws. The most frequent dimensions were 50 × 15 mm for the wrapped arm and 50 × 125 mm for the bare JSON arm, each in 15/28 draws. There were zero physical passes on the eight broad sham draws per arm. These counts describe the observed schedule prefix. The missing slots prevent reporting the full paired comparison. The completed prefix and the four unobserved slots per arm bound each arm to at most four successes, below the six-success G3 planning requirement.

## Run and artifact

One A100-SXM4-80GB on Runpod ran the pinned native BF16 stack with Torch 2.11.0+cu128 and Transformers 5.17.0. The arithmetic probe returned identical raw IDs at the repeated seed. The 56 beam draws took 12.077 s median wall time and 12.075 s median CUDA time, with 528 denoiser and 536 encoder calls per draw. Peak memory was 7.307 GiB allocated and 7.379 GiB reserved. The invocation recorded 717.965 s before interruption. Runpod teardown was verified 870.328 s after provider start.

The raw archive is `runs/verifier-rl-sigma-g25-20261210-052640/sigma-g25-results.zip` with SHA-256 `ed18a353dfba08485d32aa79be83334372a99086523a1885c6e4519a3de623dd`. The directory contains both verification receipts, exact missing slot IDs, the runtime receipt and the teardown receipt. [Evidence inventory](../../EVIDENCE.md) · [Compute ledger](../../BUDGET.md)

The external verification reported by the researcher reproduced the 56 failure verdicts, 16 solver-certified feasible-material sets, 56 scheduled slot identities and 179 manifest entries. Local regrading reproduced 72/72 aluminum selections, 72/72 width-50 selections and 0/72 physically valid designs across G2 and G2.5. All G2.5 outputs reached their first EOS in block two. The archive contains 14,336 generated tokens, of which 12,347 follow that EOS.

## Verified G2 diagnosis

CPU replay matched the exact prompt text, input IDs, raw decoded text and EOS-trimmed answers for all 16 archived draws. The tokenizer assets matched their pinned hashes. The template added an empty system turn, the single user message and an assistant prefix with a closed thinking tag. The 294–296 prompt tokens fit the 4,096-token context with room for the 256-token generation. The prompt included the opening wrapper tag without a literal closing-tag example. The material names and SI conversions matched the oracle, and the prompt had no width-50 example. The prompt listed aluminum first. That ordering and the terse wrapper instruction remain hypotheses for a future study.

The draws used 16 distinct seeds and produced three distinct raw token sequences. The first EOS occurred after 34 or 35 visible tokens. The sampler still emitted its full 256-token budget, leaving 220–221 tokens after EOS. Neither wrapper tag appears in the raw decoded text. [Replay receipt](g2-output-audit.json) · [Original smoke](../sigma-instruct-smoke-v1/report.md)

| G2 metric | Observed result |
| --- | ---: |
| Wrapped format compliance and historical strict passes | 0/16 and 0/16 |
| Bare JSON extraction and feasible material | 16/16 and 16/16 |
| Valid dimensional domain after adding only the tags | 9/16 |
| Exact physical passes after adding only the tags | 0/16 |
| Dominant material and width | Aluminum 16/16 and 50 mm 16/16 |
| Distinct dimensions | 50 × 125 mm (7), 50 × 15 mm (7), 50 × 12 mm (2) |
| Violations after adding only the tags | 5 slenderness, 2 aspect, 7 stress plus deflection, 2 mass |

The three decoded forms are compatible with a repeated answer pattern. The archive does not identify its cause or establish accuracy across the wider task population. All eight G2 tasks allowed aluminum, so the new aluminum-removal cases directly test that preference.
