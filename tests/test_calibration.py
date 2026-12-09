from dataclasses import replace
from pathlib import Path

import pytest

from continuous_rlvr import _beam, run, sigma
from continuous_rlvr.archive import export_run, verify_archive
from continuous_rlvr.calibration import calibration_messages, calibration_verdict
from continuous_rlvr.codec import canonical, read_json
from continuous_rlvr.config import CALIBRATION_BARE_JSON, CALIBRATION_WRAPPED, Config
from continuous_rlvr.evaluate import evaluate, markdown
from continuous_rlvr.generation import Generation
from continuous_rlvr.tasks import generate_panel

ROOT = Path(__file__).resolve().parents[1]


def test_calibration_response_contracts_share_the_exact_oracle():
    task = generate_panel("calibration", 71, 0, 1)[0]
    design = _beam.minimum_design(task.beam, "Al6061-T6")
    response = canonical(
        {"material": design.material, "b_mm": design.width, "h_mm": design.height}
    ).decode()
    wrapped = f"<answer>{response}</answer>"
    assert calibration_verdict(task, response, CALIBRATION_BARE_JSON)["format_specific_pass"]
    original = calibration_verdict(task, response, CALIBRATION_WRAPPED)
    assert original["physical_pass"] and not original["historical_strict_pass"]
    assert calibration_verdict(task, wrapped, CALIBRATION_WRAPPED)["historical_strict_pass"]
    assert not calibration_verdict(task, wrapped, CALIBRATION_BARE_JSON)["format_compliant"]
    assert not calibration_verdict(task, "```json\n" + response + "\n```", CALIBRATION_BARE_JSON)[
        "schema_extractable"
    ]
    assert not calibration_verdict(
        task, response.replace('"b_mm":', '"b_mm":5,"b_mm":'), CALIBRATION_BARE_JSON
    )["schema_extractable"]


def test_calibration_prompt_archive_and_resume(scratch, monkeypatch):
    raw = read_json(ROOT / "configs/smoke/sigma.json")
    raw["purpose"] = "calibration"
    raw["arms"] = [
        {**raw["arms"][0], "arm_id": name} for name in (CALIBRATION_WRAPPED, CALIBRATION_BARE_JSON)
    ]
    config = Config.parse(raw)
    tasks = generate_panel("calibration", 71, 0, 1)
    work = scratch / "test-calibration"
    monkeypatch.setattr(
        run,
        "source_identity",
        lambda: {"commit": "a" * 40, "dirty": False, "package_sha256": "b" * 64},
    )
    monkeypatch.setattr(run, "runtime_identity", lambda **_: {"stub": True})
    monkeypatch.setattr(sigma, "require_ready", lambda *args: None)

    probe = Generation(
        "probe", [1], [11, *([2] * 255)], "", "", "eos", 0, 0, 255, 528, 536, 1.0, 1, 1, 0.01
    )

    class StubBackend:
        identity = {"test_backend": True}

        def model_card_probe(self, config):
            return {"primary": probe.record(), "repeat": probe.record(), "exact_token_repeat": True}

        def generate(self, task, slot, arm, config):
            prompt = calibration_messages(task, arm.arm_id)[0]["content"]
            rendered = (
                "<|im_start|>system\n<|im_end|>\n<|im_start|>user\n"
                f"{prompt}<|im_end|>\n<|im_start|>assistant\n<think></think>"
            )
            design = _beam.minimum_design(task.beam, "Al6061-T6")
            response = canonical(
                {"material": design.material, "b_mm": design.width, "h_mm": design.height}
            ).decode()
            return replace(probe, rendered_prompt=rendered, response=response)

    monkeypatch.setattr(sigma, "load_backend", lambda snapshot: StubBackend())
    run.prepare(work, config, tasks, b"# Frozen calibration fixture\n")
    assert run.infer(work, 2, False)["complete"] == 2
    partial = scratch / "partial.zip"
    assert export_run(work, partial)["regraded"] == 2
    assert run.infer(work, 0, True)["complete"] == 8
    full = scratch / "complete.zip"
    assert export_run(work, full)["complete"]
    assert verify_archive(full)["regraded"] == 8
    grades = evaluate(run.Run.open(work))
    bare = grades["per_arm"][CALIBRATION_BARE_JSON]
    wrapped = grades["per_arm"][CALIBRATION_WRAPPED]
    assert bare["physical_pass"] == wrapped["physical_pass"] == 4
    assert bare["format_specific_pass"] == 4 and wrapped["format_specific_pass"] == 0
    assert wrapped["historical_strict_pass"] == 0 and wrapped["material_counts"] == {"Al6061-T6": 4}
    assert len(grades["per_draw"]) == 8 and "Historical strict pass" in markdown(grades)
    prompts = work / "prompts.jsonl"
    prompts.write_bytes(prompts.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Frozen input hash"):
        run.Run.open(work)
