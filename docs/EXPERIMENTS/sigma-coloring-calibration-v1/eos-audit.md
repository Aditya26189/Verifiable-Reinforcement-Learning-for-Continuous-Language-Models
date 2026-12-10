# Stopping Sigma after a committed EOS block

The pinned `generate` function commits each whole block at the terminal readout. Its public stop-string path inspects the generated IDs through a decoder callback at that point, before advancing the prefix cache. The ordinary runner asks for all blocks and trims to EOS ID 11 after inference. The inspected sampler has no native EOS-token flag. [Pinned generation source](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-3B-instruct/blob/82ec3a7ae90ae4b9d50311ae9cc055202b7d0f30/modeling_nemotron_labs_sigma.py#L750)

The candidate uses that existing decision point and a callback that emits a fixed sentinel exactly when the committed generated IDs contain ID 11. It ignores EOS in prompt IDs and uses no in-progress readout. If the executed blocks are identical, they contain the same first EOS and therefore decode to the same answer. This reasoning depends on one fresh generator per draw. A reused generator would advance through fewer random draws, changing later samples. The native calibration continues to use the original full-budget execution.

| Check | Result |
| --- | --- |
| G2.5 archive replay | All 56 archived continuations had EOS in block two. Cutting at that block boundary reproduced all 56 exact decoded answers with the pinned tokenizer. |
| Saved archive token accounting | 14,336 generated tokens and 12,347 tokens after first EOS. Of those, 10,752 lie in whole later blocks. The remaining 1,595 post-EOS tokens are in the blocks containing EOS. |
| CPU implementation check | Executed the hash-verified upstream loop with a small synthetic denoiser and two seeds. All 12 fixtures matched raw committed prefixes, EOS position, common latent and readout tensors bit-for-bit, and repeat-seed behavior. The fixtures cover first/last positions of relevant blocks, final-block EOS and no EOS. |
| Native checkpoint parity and synchronized speed | Pending a compatible authorized GPU. No optimization is accepted for scientific inference. |

To validate on native BF16, use the same checkpoint, graph prompts, within-pair seeds, token cap, stack and hardware. Record original `native-full-block-budget` and candidate `native-committed-eos-v1` as separate runtimes. For isolated parity checks, repeat both versions at the same seed and compare raw prefixes through the committed EOS block, decoded answers, exact verdicts, finite common latents/readouts and actual denoiser and encoder counts. Require exact equality of common discrete outputs and recorded numerical tensors. Record unchanged behavior when the cap is reached without EOS. Keep full raw sequences distinct from shortened sequences. The parity fixtures exercise EOS in the prompt so that it cannot trigger termination.

After parity, time both variants in a single allocation with warm-ups outside the measured sample, fresh per-slot generators, balanced execution order and hooks limited to the same production measurements on both variants. Report paired synchronized CUDA times, end-to-end time, memory, NFE and number of later blocks actually skipped. Report any synchronization overhead from the block check. With the 64-token graph budget, only a first-block EOS can save a block. The archived token counts are not a latency estimate. The potential change is routine stopping behavior and carries no novelty claim.

Run the local check with Python, Torch and Transformers and the repository package available.

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
$snapshot = 'inputs/upstream/sigma/82ec3a7ae90ae4b9d50311ae9cc055202b7d0f30'
$archive = 'runs/verifier-rl-sigma-g25-20261210-052640/sigma-g25-results.zip'
python docs/EXPERIMENTS/sigma-coloring-calibration-v1/audit_eos.py --snapshot $snapshot --archive $archive --out runs/sigma-coloring-eos-audit-v1.json
```
