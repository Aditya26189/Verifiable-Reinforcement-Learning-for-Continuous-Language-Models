"""Replay archived EOS decodes and test the pinned block loop using CPU tensors."""

import argparse
import ast
import math
from collections import Counter
from itertools import zip_longest
from pathlib import Path
from types import SimpleNamespace
from typing import Optional
from zipfile import ZipFile

import torch
from transformers import PreTrainedTokenizerFast

from continuous_rlvr.archive import verify_archive
from continuous_rlvr.codec import canonical, file_sha256, write_json
from continuous_rlvr.config import SIGMA_PRESETS
from continuous_rlvr.run import Run
from continuous_rlvr.sigma import EOS, SNAPSHOT_HASHES, completion_info

SOURCE = "modeling_nemotron_labs_sigma.py"
STOP = "committed-token-eos"


class CommittedEOS:
    """Native stop-string adapter keyed on EOS IDs rather than decoded substrings."""

    def decode(self, ids, *, skip_special_tokens):
        return STOP if EOS in ids else ""


def native_block_loop(snapshot):
    path = snapshot / SOURCE
    if file_sha256(path) != SNAPSHOT_HASHES[SOURCE]:
        raise ValueError("Native sampler source differs from the pinned revision")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    (generate,) = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "generate"
    ]
    namespace = {
        "torch": torch,
        "math": math,
        "Optional": Optional,
        "F": torch.nn.functional,
        "KVCache": lambda _: [],
    }
    exec(compile(ast.Module(body=[generate], type_ignores=[]), str(path), "exec"), namespace)
    return namespace["generate"]


class ToyDenoiser:
    config = SimpleNamespace(embed_dim=2, num_hidden_layers=1, pad_token_id=0)

    def __init__(self, eos_position):
        self.eos_position = eos_position
        self.states = []
        self.encode_calls = 0

    def gamma_bounds(self):
        return torch.tensor(-3.0), torch.tensor(3.0)

    def replaid_embedding_matrix(self):
        return torch.eye(2)

    def _log_snr_gamma_grid(self, steps, first, last, device):
        return torch.linspace(first, last, steps + 1, device=device, dtype=torch.float64)

    def _encode_clean(self, ids, start, positions, valid, cache):
        self.encode_calls += 1
        cache.append(ids.sum().item())

    def _denoise_block(self, z, gamma, cache, valid, positions, matrix, cond, guidance):
        features = torch.tanh(z + gamma + sum(cache) / 100)
        if cond is not None:
            features = features + cond * 0.01
        logits = features[..., :1] * torch.arange(12, dtype=z.dtype)
        logits[..., EOS] = -100
        if self.eos_position is not None:
            logits[..., EOS].masked_fill_(positions == self.eos_position + 2, 100)
        self.states.append((z.clone(), features.clone(), logits.clone()))
        return logits, features, features, 2 if guidance != 1 else 1


def exercise_native_loop(snapshot):
    generate = native_block_loop(snapshot)
    tokenizer = CommittedEOS()
    prompt = torch.tensor([[1, EOS]])

    def draw(position, seed, optimized):
        model = ToyDenoiser(position)
        generator = torch.Generator(device="cpu").manual_seed(seed)
        kwargs = {"tokenizer": tokenizer, "stop_strings": [STOP]} if optimized else {}
        ids, nfe = generate(
            model,
            prompt,
            max_new_tokens=256,
            generator=generator,
            **SIGMA_PRESETS["card-ddim-32"],
            **kwargs,
        )
        assert torch.equal(ids[:, :2], prompt)
        return ids[0, 2:].tolist(), nfe, model

    results = []
    for position in (0, 31, 32, 63, 255, None):
        for seed in (451, 12076):
            full, full_nfe, full_model = draw(position, seed, False)
            stopped, stopped_nfe, stopped_model = draw(position, seed, True)
            repeated, repeat_nfe, repeat_model = draw(position, seed, True)
            blocks = 8 if position is None else position // 32 + 1
            assert stopped == repeated == full[: blocks * 32]
            assert completion_info(full, set())[:2] == completion_info(stopped, set())[:2]
            assert (full_nfe, stopped_nfe, repeat_nfe) == (528, blocks * 66, blocks * 66)
            assert (full_model.encode_calls, stopped_model.encode_calls) == (8, blocks)
            for matched, changed, repeat in zip_longest(
                full_model.states[: blocks * 33], stopped_model.states, repeat_model.states
            ):
                assert matched is not None and changed is not None and repeat is not None
                for expected, actual, again in zip(matched, changed, repeat, strict=True):
                    assert torch.isfinite(actual).all()
                    assert torch.equal(expected, actual) and torch.equal(actual, again)
            results.append(
                {
                    "seed": seed,
                    "eos_position": position,
                    "committed_blocks": blocks,
                    "matching_denoiser_steps": blocks * 33,
                    "optimized_nfe": stopped_nfe,
                }
            )
    return results


def replay_archive(snapshot, archive):
    for name in (
        "tokenizer.json",
        "tokenizer_config.json",
        "special_tokens_map.json",
        "chat_template.jinja",
    ):
        if file_sha256(snapshot / name) != SNAPSHOT_HASHES[name]:
            raise ValueError(f"Unexpected Sigma tokenizer asset: {name}")
    checked = verify_archive(archive)
    if (checked["planned"], checked["regraded"]) != (64, 56):
        raise ValueError("Expected the partial G2.5 archive")
    tokenizer = PreTrainedTokenizerFast.from_pretrained(snapshot, local_files_only=True)
    assert tokenizer.eos_token_id == EOS
    with ZipFile(archive) as saved:
        run = Run.from_files([n for n in saved.namelist() if n != "MANIFEST.json"], saved.read)
    summary = Counter()
    special = set(tokenizer.all_special_ids)
    for row in run.records.values():
        record = row["generation"]
        raw = record["raw_token_ids"]
        content, eos, waste, _ = completion_info(raw, special)
        cutoff = len(raw) if eos is None else 32 * (eos // 32 + 1)
        kept, first, _, _ = completion_info(raw[:cutoff], special)
        assert (kept, first) == (content, eos) and waste == record["wasted_tokens"]
        assert tokenizer.decode(kept, skip_special_tokens=True) == record["response"]
        summary.update(
            {
                "decoded_matches": 1,
                "generated_tokens": len(raw),
                "tokens_after_eos": waste,
                "slots_ending_at_block_2": cutoff == 64,
                "later_block_tokens": len(raw) - cutoff,
            }
        )
    return dict(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = {
        "source_sha256": file_sha256(args.snapshot / SOURCE),
        "torch": torch.__version__,
        "archive_sha256": file_sha256(args.archive),
        "archive_replay": replay_archive(args.snapshot, args.archive),
        "cpu_toy_cases": exercise_native_loop(args.snapshot),
    }
    write_json(args.out, result)
    print(canonical(result).decode())


if __name__ == "__main__":
    main()
