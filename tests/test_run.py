from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import pytest

from continuous_rlvr import run as runner
from continuous_rlvr.archive import export_run, verify_archive
from continuous_rlvr.cli import main
from continuous_rlvr.codec import read_json
from continuous_rlvr.config import Config
from continuous_rlvr.evaluate import evaluate
from continuous_rlvr.generation import MockBackend, RunBlocked, RunIncomplete
from continuous_rlvr.tasks import generate_panel

CONFIG_PATH = Path(__file__).resolve().parents[1] / "configs" / "smoke" / "mock.json"


@pytest.fixture
def planned(scratch):
    root = scratch / "run"
    config = Config.read(CONFIG_PATH)
    tasks = generate_panel("fixture", 20261208, 1, 1)
    runner.prepare(root, config, tasks, b"# Frozen test\n")
    return root


def test_config_rejects_unknown_settings():
    raw = deepcopy(read_json(CONFIG_PATH))
    raw["sampling"]["top_p"] = 0.9
    with pytest.raises(ValueError, match="Sampling fields"):
        Config.parse(raw)


def test_cli_dry_run_and_roundtrip(scratch, capsys):
    panel = scratch / "panel.jsonl"
    args = [
        "data",
        "prepare",
        "--split",
        "fixture",
        "--seed",
        "20261208",
        "--switch-families",
        "2",
        "--sham-families",
        "2",
        "--out",
        str(panel),
    ]
    assert main([*args, "--dry-run"]) == 0
    assert not panel.exists()
    assert main(args) == 0
    protocol = scratch / "protocol.md"
    protocol.write_text("Synthetic fixture", encoding="utf-8")
    root = scratch / "run"
    args = [
        "schedule",
        "--config",
        str(CONFIG_PATH),
        "--tasks",
        str(panel),
        "--protocol",
        str(protocol),
        "--out",
        str(root),
    ]
    assert main([*args, "--dry-run"]) == 0
    assert not root.exists()
    assert main(args) == 0
    assert runner.infer(root, 2, False)["complete"] == 2
    with pytest.raises(RunBlocked, match="--resume"):
        runner.infer(root, 0, False)
    partial = scratch / "partial.zip"
    assert export_run(root, partial)["complete"] is False
    assert verify_archive(partial)["regraded"] == 2
    with pytest.raises(RunIncomplete, match="2/64"):
        evaluate(runner.Run.open(root))
    first_rows = runner.Run.open(root).records
    assert main(["infer", "--run-dir", str(root), "--resume"]) == 0
    run = runner.Run.open(root)
    assert all(run.records[key] == row for key, row in first_rows.items())
    assert len({slot.seed for slot in run.slots.values()}) == 64
    summary = evaluate(run)
    assert summary["synthetic"] and summary["complete"] == 64
    assert summary["paired_pointwise_intervals"]["pass@1"]["family_count"] == 4
    assert isinstance(summary["paired_pointwise_intervals"]["pass@1"]["ci95_pointwise"], list)
    archive = scratch / "result.zip"
    assert main(["export", "--run-dir", str(root), "--out", str(archive)]) == 0
    assert main(["verify", "--archive", str(archive)]) == 0
    assert main(["report", "--run-dir", str(root), "--out", str(scratch / "report")]) == 0
    assert "Synthetic CPU fixture" in (scratch / "report" / "report.md").read_text(encoding="utf-8")
    assert "regraded" in capsys.readouterr().out


def test_interrupted_slot_retries_at_same_seed(planned, monkeypatch):
    first = next(iter(runner.Run.open(planned).slots.values()))
    original = MockBackend.generate

    def interrupt(*_):
        raise KeyboardInterrupt

    monkeypatch.setattr(MockBackend, "generate", interrupt)
    with pytest.raises(KeyboardInterrupt):
        runner.infer(planned, 1, False)
    partial = runner.Run.open(planned)
    assert not partial.records
    assert any(e["event"] == "interrupted" for e in partial.events.values())
    monkeypatch.setattr(MockBackend, "generate", original)
    assert runner.infer(planned, 1, True)["complete"] == 1
    resumed = runner.Run.open(planned)
    assert resumed.records[first.slot_id]["slot"]["seed"] == first.seed


def test_wall_cap_prevents_new_attempt_when_exhausted(scratch, monkeypatch):
    root = scratch / "bounded"
    config = read_json(CONFIG_PATH)
    config["budget"]["wall_seconds_cap"] = 1
    runner.prepare(root, Config.parse(config), generate_panel("fixture", 7, 1, 0), b"# Budget test")
    ticks = iter((0.0, 1.1, 1.2))
    monkeypatch.setattr(runner.time, "perf_counter", lambda: next(ticks))
    result = runner.infer(root, 0, False)
    assert result["budget_stopped"] and result["complete"] == 0
    with pytest.raises(RunBlocked, match="budget exhausted"):
        runner.infer(root, 0, True)


def test_runtime_fingerprint_blocks_resume(planned, monkeypatch):
    runner.infer(planned, 1, False)
    monkeypatch.setattr(runner, "runtime_identity", lambda **_: {"python": "different"})
    with pytest.raises(RunBlocked, match="Runtime fingerprint changed"):
        runner.infer(planned, 1, True)


def test_record_and_schedule_corruption_detected(planned):
    runner.infer(planned, 1, False)
    file = next((planned / "records").glob("*.json"))
    file.write_bytes(file.read_bytes().replace(b'"status":"complete"', b'"status":"damaged"'))
    with pytest.raises(ValueError, match="result record"):
        runner.Run.open(planned)
    (planned / "config.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="Frozen input hash"):
        runner.Run.open(planned)


@pytest.mark.parametrize("malicious", ["../config.json", "C:/file.json", "inputs/model.bin"])
def test_archive_disallows_foreign_paths(scratch, malicious):
    archive = scratch / "unsafe.zip"
    with ZipFile(archive, "w") as out:
        out.writestr(malicious, "data")
    with pytest.raises(ValueError, match="Unsafe"):
        verify_archive(archive)


def test_symlink_archive_member_refused(scratch):
    archive = scratch / "unsafe.zip"
    with ZipFile(archive, "w") as out:
        link = ZipInfo("config.json")
        link.create_system = 3
        link.external_attr = 0o120777 << 16
        out.writestr(link, "other.json")
    with pytest.raises(ValueError, match="Unsafe"):
        verify_archive(archive)
