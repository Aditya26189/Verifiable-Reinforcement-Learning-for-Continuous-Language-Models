"""Replay the frozen G2 tokenizer inputs and audit its sixteen raw responses on CPU."""

import argparse
import re
from collections import Counter
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

from transformers import PreTrainedTokenizerFast

from continuous_rlvr import _beam
from continuous_rlvr.archive import verify_archive
from continuous_rlvr.codec import canonical, file_sha256, loads, sha256, write_json
from continuous_rlvr.run import Run
from continuous_rlvr.sigma import EOS, SNAPSHOT_HASHES
from continuous_rlvr.tasks import grade


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    assets = (
        "tokenizer.json",
        "tokenizer_config.json",
        "special_tokens_map.json",
        "chat_template.jinja",
    )
    hashes = {name: file_sha256(args.snapshot / name) for name in assets}
    assert hashes == {name: SNAPSHOT_HASHES[name] for name in assets}
    digest = file_sha256(args.archive)
    assert digest == "393d1600a71d7a827d534e33371229f6532f3c366c5d433ab2e3ae7c28b3e520"
    checked = verify_archive(args.archive)
    assert checked["complete"] and checked["regraded"] == 16
    with ZipFile(args.archive) as archive:
        run = Run.from_files([n for n in archive.namelist() if n != "MANIFEST.json"], archive.read)
    tokenizer = PreTrainedTokenizerFast.from_pretrained(args.snapshot, local_files_only=True)
    assert tokenizer.eos_token_id == EOS
    rows = []
    for row in run.records.values():
        task = run.tasks[row["slot"]["task_id"]]
        g = row["generation"]
        rendered = tokenizer.apply_chat_template(
            task.messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
        assert rendered == g["rendered_prompt"] and tokenizer(rendered).input_ids == g["prompt_ids"]
        assert [message["role"] for message in task.messages] == ["user"]
        assert rendered.startswith("<|im_start|>system\n<|im_end|>\n<|im_start|>user\n")
        assert rendered.endswith("<|im_start|>assistant\n<think></think>")
        assert len(g["prompt_ids"]) + run.config.max_new_tokens <= run.config.max_context_tokens
        assert len(g["raw_token_ids"]) <= run.config.max_new_tokens
        eos = g["raw_token_ids"].index(EOS)
        assert eos == g["eos_index"] and g["stop_reason"] == "eos"
        assert tokenizer.decode(g["raw_token_ids"][:eos], skip_special_tokens=True) == g["response"]
        assert tokenizer.decode(g["raw_token_ids"], skip_special_tokens=False) == g["raw_response"]
        assert not any(tag in g["raw_response"] for tag in ("<answer>", "</answer>"))
        assert "Return one <answer> block" in rendered and "</answer>" not in rendered
        assert not re.search(r'"b_mm"\s*:\s*50\b', rendered)
        for name, material in _beam.MATERIALS.items():
            printed = re.search(re.escape(name) + r" \(([^,]+),([^,]+),([^)]+)\)", rendered)
            expected = (
                Fraction(material.modulus_pa, 10**9),
                Fraction(material.yield_pa, 10**6),
                material.density,
            )
            assert printed and tuple(map(Fraction, printed.groups())) == expected
        bare = loads(g["response"].encode("utf-8"))
        assert set(bare) == {"material", "b_mm", "h_mm"}
        wrapped = grade(task, "<answer>" + g["response"] + "</answer>")
        domain = []
        if 5 * bare["h_mm"] > Fraction(task.spec["L"]) * 1000:
            domain.append("slenderness")
        if not bare["h_mm"] <= 4 * bare["b_mm"] or not bare["b_mm"] <= 4 * bare["h_mm"]:
            domain.append("aspect")
        rows.append(
            {
                "slot_id": row["slot"]["slot_id"],
                "task_id": task.task_id,
                "stratum": task.stratum,
                "case": task.case,
                "seed": row["slot"]["seed"],
                "prompt_tokens": len(g["prompt_ids"]),
                "raw_tokens": len(g["raw_token_ids"]),
                "eos_index": eos,
                "visible_tokens": g["completion_tokens"],
                "post_eos_tokens": g["wasted_tokens"],
                "raw_token_sha256": sha256(canonical(g["raw_token_ids"])),
                "prompt_contains_standalone_50": bool(
                    re.search(r"(?<![\d.])50(?![\d.])", rendered)
                ),
                "bare_json": bare,
                "frozen_verdict": row["verdict"],
                "wrapper_only_verdict": wrapped,
                "domain_failures": domain,
            }
        )
    summary = {
        "reproduced_rendered_prompts_and_token_ids": len(rows),
        "reproduced_raw_and_trimmed_decodes": len(rows),
        "unique_seeds": len({row["seed"] for row in rows}),
        "unique_raw_token_sequences": len({row["raw_token_sha256"] for row in rows}),
        "prompts_with_standalone_50": sum(row["prompt_contains_standalone_50"] for row in rows),
        "frozen_strict_passes": sum(row["frozen_verdict"]["strict_pass"] for row in rows),
        "wrapper_only_passes": sum(row["wrapper_only_verdict"]["strict_pass"] for row in rows),
        "wrapper_only_failures": Counter(
            tag for row in rows for tag in row["wrapper_only_verdict"]["failures"]
        ),
        "domain_failures": Counter(tag for row in rows for tag in row["domain_failures"]),
        "token_lengths": {
            key: [min(r[key] for r in rows), max(r[key] for r in rows)]
            for key in (
                "prompt_tokens",
                "raw_tokens",
                "visible_tokens",
                "eos_index",
                "post_eos_tokens",
            )
        },
        "eos_indices": {
            str(index): n for index, n in Counter(r["eos_index"] for r in rows).items()
        },
    }
    write_json(
        args.out,
        {
            "archive_sha256": digest,
            "run_sha256": run.run_sha256,
            "tokenizer_assets": hashes,
            "cpu_replay_versions": {
                name: version(name) for name in ("transformers", "tokenizers", "jinja2")
            },
            "summary": summary,
            "rows": rows,
        },
    )
    print(canonical(summary).decode("utf-8"))


if __name__ == "__main__":
    main()
