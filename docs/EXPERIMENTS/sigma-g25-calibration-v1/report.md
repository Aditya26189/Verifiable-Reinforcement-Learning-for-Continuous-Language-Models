# Sigma baseline calibration status

**G3 HOLD.** The calibration is prepared with 16 tasks, eight families, two prompt arms and 64 scheduled slots. There are zero G2.5 generations and zero new GPU or dollar charges. Format compliance, physical correctness, concentration and trace parity for the calibration arms await an authorized allocation. [Frozen protocol](protocol.md) · [Decision](decision.md)

On 10 December 2026 IST, a CPU preflight rendered all 32 frozen task–format prompts with the hash-verified tokenizer. The wrapped prompts used 294–296 input tokens and the bare JSON prompts used 289–291. All fit the frozen context limit with the 256-token generation budget. The staged Runpod loader and worker passed Bash syntax checks, and the transfer payload reconstructed the execution bundle byte-for-byte. [Frozen artifact hashes](frozen/artifacts.json)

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
