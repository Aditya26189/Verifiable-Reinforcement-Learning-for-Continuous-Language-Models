"""Frozen schedules, verified records and resumable inference."""

import os
import re
import time
import traceback
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .calibration import PROMPT_MANIFEST, calibration_messages, calibration_prompt_bytes
from .codec import canonical, exact_fields, integer, loads, sha256, utc_now, write_bytes, write_json
from .config import Config
from .generation import Backend, Generation, MockBackend, RunBlocked, RunIncomplete
from .provenance import runtime_identity, source_identity
from .schedule import Slot, schedule
from .tasks import Task, grade, parse_task, task_bytes, validate_panel

FROZEN_CONTENTS = ("config.json", "protocol.md", "schedule.json", "tasks.jsonl")
RECORD_NAME = re.compile(r"records/([0-9a-f]{64})\.json")
EVENT_NAME = re.compile(r"events/([0-9]{6})-(run|[0-9a-f]{64})-(start|ready|end)\.json")


def _json_bytes(value: Any) -> bytes:
    return canonical(value) + b"\n"


def plan(config: Config, tasks: list[Task], protocol: bytes) -> tuple[dict[str, bytes], list[Slot]]:
    validate_panel(tasks)
    if not protocol.strip():
        raise ValueError("Freeze a nonempty experiment protocol")
    protocol.decode("utf-8")
    draws = schedule(config, tasks)
    files = {
        "config.json": _json_bytes(config.raw),
        "tasks.jsonl": task_bytes(tasks),
        "schedule.json": _json_bytes([asdict(slot) for slot in draws]),
        "protocol.md": protocol,
    }
    if config.purpose == "calibration":
        files[PROMPT_MANIFEST] = calibration_prompt_bytes(tasks, config.arms)
    return files, draws


def prepare(root: Path, config: Config, tasks: list[Task], protocol: bytes) -> None:
    files, _ = plan(config, tasks, protocol)
    source = source_identity()
    if config.purpose != "fixture" and (not source["commit"] or source["dirty"]):
        raise RunBlocked("Real schedules require a frozen source commit")
    root.mkdir(parents=True)
    for name, data in files.items():
        write_bytes(root / name, data)
    write_json(
        root / "freeze.json",
        {
            "schema_version": "1.0",
            "experiment_id": config.experiment_id,
            "files": {name: sha256(data) for name, data in files.items()},
            "source": source,
            "created_utc": utc_now(),
        },
    )


def run_files(root: Path) -> list[str]:
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Run directory is missing or unsafe")
    files = [*FROZEN_CONTENTS, "freeze.json"]
    if (root / PROMPT_MANIFEST).exists() or (root / PROMPT_MANIFEST).is_symlink():
        files.append(PROMPT_MANIFEST)
    for folder, naming in (("records", RECORD_NAME), ("events", EVENT_NAME)):
        directory = root / folder
        if directory.is_symlink():
            raise ValueError(f"Symlink in {folder} directory")
        if directory.exists():
            for path in sorted(directory.iterdir()):
                if path.name.startswith(".partial-") and path.is_file() and not path.is_symlink():
                    continue
                name = f"{folder}/{path.name}"
                if not naming.fullmatch(name) or not path.is_file() or path.is_symlink():
                    raise ValueError(f"Unrecognized run artifact: {name}")
                files.append(name)
    for name in files:
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or unsafe run artifact: {name}")
    return files


@dataclass
class Run:
    config: Config
    tasks: dict[str, Task]
    slots: dict[str, Slot]
    freeze: dict[str, Any]
    run_sha256: str
    records: dict[str, dict[str, Any]]
    events: dict[str, dict[str, Any]]

    @classmethod
    def from_files(cls, names: list[str], read: Callable[[str], bytes]) -> "Run":
        if (
            len(names) != len(set(names))
            or set(FROZEN_CONTENTS) - set(names)
            or "freeze.json" not in names
        ):
            raise ValueError("Duplicate or missing frozen run files")
        frozen = loads(read("freeze.json"))
        exact_fields(
            frozen, {"schema_version", "experiment_id", "files", "source", "created_utc"}, "Freeze"
        )
        if frozen["schema_version"] != "1.0":
            raise ValueError("Unsupported frozen run version")
        config_data = read("config.json")
        if not isinstance(frozen["files"], dict) or frozen["files"].get("config.json") != sha256(
            config_data
        ):
            raise ValueError("Frozen input hash mismatch")
        config = Config.parse(loads(config_data))
        frozen_contents = FROZEN_CONTENTS
        if config.purpose == "calibration":
            frozen_contents = (*FROZEN_CONTENTS, PROMPT_MANIFEST)
        if set(frozen_contents) - set(names):
            raise ValueError("Missing frozen calibration prompts")
        exact_fields(frozen["files"], set(frozen_contents), "Frozen file map")
        content = {name: read(name) for name in frozen_contents}
        if {name: sha256(data) for name, data in content.items()} != frozen["files"]:
            raise ValueError("Frozen input hash mismatch")
        tasks = [parse_task(loads(line)) for line in content["tasks.jsonl"].splitlines()]
        expected, slots = plan(config, tasks, content["protocol.md"])
        if content != expected or frozen["experiment_id"] != config.experiment_id:
            raise ValueError("Frozen schedule or canonical inputs disagree")
        run = cls(
            config,
            {t.task_id: t for t in tasks},
            {s.slot_id: s for s in slots},
            frozen,
            sha256(canonical(frozen)),
            {},
            {},
        )
        for name in names:
            if EVENT_NAME.fullmatch(name):
                run.events[name] = loads(read(name))
        run.validate_events()
        for name in names:
            match = RECORD_NAME.fullmatch(name)
            if match:
                run.records[match[1]] = run.validate_record(match[1], loads(read(name)))
            elif name not in frozen_contents and name != "freeze.json" and name not in run.events:
                raise ValueError(f"Unrecognized run artifact: {name}")
        for name, event in run.events.items():
            match = EVENT_NAME.fullmatch(name)
            if match[2] != "run" and event["event"] == "complete":
                record = run.records.get(match[2])
                if record is None or record["invocation"] != int(match[1]):
                    raise ValueError("Completion event has no corresponding immutable record")
        return run

    @classmethod
    def open(cls, root: Path) -> "Run":
        return cls.from_files(run_files(root), lambda name: (root / name).read_bytes())

    def validate_events(self) -> None:
        runtimes = set()
        for name, event in self.events.items():
            match = EVENT_NAME.fullmatch(name)
            sequence, key, phase = match.groups()
            if (
                not isinstance(event, dict)
                or event.get("run_sha256") != self.run_sha256
                or type(event.get("epoch")) not in {int, float}
                or not 0 < event["epoch"] < float("inf")
                or not isinstance(event.get("utc"), str)
            ):
                raise ValueError("Event does not belong to this run")
            if phase == "start":
                if event.get("event") != "started":
                    raise ValueError("Malformed start event")
                if key == "run":
                    if not isinstance(event.get("runtime"), dict):
                        raise ValueError("Invocation lacks a runtime identity")
                    runtimes.add(sha256(canonical(event["runtime"])))
                elif (
                    key not in self.slots or f"events/{sequence}-run-start.json" not in self.events
                ):
                    raise ValueError("Event references an unknown slot or invocation")
            elif phase == "ready":
                if (
                    key != "run"
                    or event.get("event") != "backend_ready"
                    or f"events/{sequence}-run-start.json" not in self.events
                    or self.config.purpose not in {"smoke", "calibration"}
                ):
                    raise ValueError("Unexpected GPU probe event")
                card = event["card_probe"]
                if card is not None:
                    arm = self.config.arms[0]
                    first = Generation.parse(card["primary"], self.config, arm)
                    second = Generation.parse(card["repeat"], self.config, arm)
                    if card["exact_token_repeat"] != (first.raw_token_ids == second.raw_token_ids):
                        raise ValueError("Seed parity receipt disagrees with saved tokens")
            else:
                if f"events/{sequence}-{key}-start.json" not in self.events:
                    raise ValueError("End event lacks a start")
                allowed = (
                    {"invocation_end"}
                    if key == "run"
                    else {"complete", "infra_error", "interrupted"}
                )
                if event.get("event") not in allowed:
                    raise ValueError("Unknown run event status")
        if len(runtimes) > 1:
            raise ValueError("Run contains mixed runtime identities")

    def validate_record(self, slot_id: str, row: Any) -> dict[str, Any]:
        exact_fields(
            row,
            {
                "schema_version",
                "status",
                "slot",
                "run_sha256",
                "task",
                "arm",
                "invocation",
                "runtime_sha256",
                "backend",
                "generation",
                "verdict",
                "verifier_seconds",
                "record_sha256",
                "finished_utc",
            },
            "Record",
        )
        if row["schema_version"] != "1.0" or row["status"] != "complete":
            raise ValueError("Unsupported result record")
        if slot_id not in self.slots or row["run_sha256"] != self.run_sha256:
            raise ValueError("Unexpected record key or frozen run identity")
        raw = {key: value for key, value in row.items() if key != "record_sha256"}
        if sha256(canonical(raw)) != row["record_sha256"]:
            raise ValueError("Record hash mismatch")
        slot = self.slots[slot_id]
        task = self.tasks[slot.task_id]
        arm = next(item for item in self.config.arms if item.arm_id == slot.arm_id)
        sequence = integer(row["invocation"], "Invocation", 1, 999999)
        start = self.events.get(f"events/{sequence:06d}-run-start.json")
        if (
            start is None
            or f"events/{sequence:06d}-{slot_id}-start.json" not in self.events
            or sha256(canonical(start["runtime"])) != row["runtime_sha256"]
            or row["slot"] != asdict(slot)
            or row["arm"] != asdict(arm)
            or row["task"] != _task_identity(task, self.config, arm.arm_id)
        ):
            raise ValueError("Result provenance does not match the frozen slot")
        if arm.backend != "mock":
            ready = self.events.get(f"events/{sequence:06d}-run-ready.json")
            if ready is None or row["backend"] != ready["backend"]:
                raise ValueError("Sigma output lacks matching model load evidence")
        generation = Generation.parse(row["generation"], self.config, arm)
        if arm.backend == "mock" and generation.rendered_prompt != task.messages[0]["content"]:
            raise ValueError("Mock prompt disagrees with the frozen task")
        if self.config.purpose == "calibration":
            messages = calibration_messages(task, arm.arm_id)
            user_text = messages[0]["content"]
            expected = (
                "<|im_start|>system\n<|im_end|>\n<|im_start|>user\n"
                f"{user_text}<|im_end|>\n<|im_start|>assistant\n<think></think>"
            )
            if generation.rendered_prompt != expected:
                raise ValueError("Rendered calibration prompt differs from the frozen arm")
        if grade(task, generation.response) != row["verdict"]:
            raise ValueError("Independent verifier disagrees with the stored verdict")
        if type(row["verifier_seconds"]) not in {int, float} or row["verifier_seconds"] < 0:
            raise ValueError("Invalid verifier time")
        return row


def _task_identity(task: Task, config: Config, arm_id: str) -> dict[str, str]:
    prompt_sha256 = task.prompt_sha256
    if config.purpose == "calibration":
        prompt_sha256 = sha256(canonical(calibration_messages(task, arm_id)))
    return {
        "task_id": task.task_id,
        "family_id": task.family_id,
        "split": task.split,
        "prompt_sha256": prompt_sha256,
        "spec_sha256": task.spec_sha256,
    }


@contextmanager
def run_lock(root: Path) -> Iterator[None]:
    """A process-level lock that releases even if inference is terminated."""
    lock = root / ".run.lock"
    if lock.is_symlink():
        raise ValueError("Unsafe run lock path")
    with lock.open("ab") as stream:
        try:
            if os.name == "nt":
                from msvcrt import LK_NBLCK, locking

                locking(stream.fileno(), LK_NBLCK, 1)
            else:
                from fcntl import LOCK_EX, LOCK_NB, flock

                flock(stream.fileno(), LOCK_EX | LOCK_NB)
        except OSError as error:
            raise RunBlocked("Another process is already writing this run") from error
        yield


def _event(root: Path, run: Run, invocation: int, key: str, phase: str, **value: Any) -> None:
    name = f"events/{invocation:06d}-{key}-{phase}.json"
    event = {"run_sha256": run.run_sha256, "utc": utc_now(), "epoch": time.time(), **value}
    write_json(root / name, event)
    run.events[name] = event


def _past_usage(run: Run) -> tuple[int, float, dict[str, Any] | None]:
    last = 0
    seconds = 0.0
    runtime = None
    for name, event in sorted(run.events.items()):
        if not name.endswith("-run-start.json"):
            continue
        last = int(EVENT_NAME.fullmatch(name)[1])
        end = run.events.get(f"events/{last:06d}-run-end.json")
        elapsed = end["wall_seconds"] if end else max(0.0, time.time() - event["epoch"])
        if type(elapsed) not in {int, float} or not 0 <= elapsed < float("inf"):
            raise ValueError("Invalid budget accounting event")
        seconds += elapsed
        runtime = event["runtime"]
    return last, seconds, runtime


def infer(
    root: Path,
    max_new_records: int,
    resume: bool,
    snapshot: Path | None = None,
) -> dict[str, Any]:
    integer(max_new_records, "record limit", 0, 10**6)
    with run_lock(root):
        run = Run.open(root)
        actual_source = source_identity()
        source = run.freeze["source"]
        if (
            actual_source["package_sha256"] != source["package_sha256"]
            or actual_source["commit"] != source["commit"]
            or (run.config.purpose != "fixture" and actual_source["dirty"])
        ):
            raise RunBlocked("Source fingerprint differs from the frozen run")
        previous_invocation, spent, previous_runtime = _past_usage(run)
        pending = [slot for slot in run.slots.values() if slot.slot_id not in run.records]
        if previous_invocation and not resume:
            raise RunBlocked("Use --resume for an existing invocation")
        if not pending:
            return {"status": "complete", "new_records": 0, "complete": len(run.records)}
        if spent >= run.config.wall_seconds_cap:
            raise RunBlocked("Frozen run budget exhausted")
        real = run.config.purpose != "fixture"
        runtime = runtime_identity(probe_gpu=real)
        if previous_runtime is not None and runtime != previous_runtime:
            raise RunBlocked("Runtime fingerprint changed. Freeze a separate run.")
        if real:
            from .sigma import load_backend, require_ready

            require_ready(run.config, runtime, snapshot)
        invocation = previous_invocation + 1
        integer(invocation, "Invocation", 1, 999999)
        started = time.perf_counter()
        _event(root, run, invocation, "run", "start", event="started", runtime=runtime)
        completed = 0
        budget_stopped = False
        error_type = None
        try:
            backend = load_backend(snapshot) if real else MockBackend()
            if real:
                earlier_probes = [
                    event["card_probe"]
                    for event in run.events.values()
                    if event.get("card_probe") is not None
                ]
                if any(not probe["exact_token_repeat"] for probe in earlier_probes):
                    raise RunBlocked("Prior Sigma seed parity failed in this run")
                probe = None if earlier_probes else backend.model_card_probe(run.config)
                _event(
                    root,
                    run,
                    invocation,
                    "run",
                    "ready",
                    event="backend_ready",
                    backend=backend.identity,
                    card_probe=probe,
                )
                if probe is not None and not probe["exact_token_repeat"]:
                    raise RunBlocked("Sigma changed raw token IDs on the same-seed card probe")
            for slot in pending[: max_new_records or len(pending)]:
                if spent + time.perf_counter() - started >= run.config.wall_seconds_cap:
                    budget_stopped = True
                    break
                _infer_slot(root, run, invocation, runtime, backend, slot)
                completed += 1
        except (Exception, KeyboardInterrupt) as error:
            error_type = type(error).__name__
            raise
        finally:
            _event(
                root,
                run,
                invocation,
                "run",
                "end",
                event="invocation_end",
                wall_seconds=time.perf_counter() - started,
                error_type=error_type,
            )
        remaining = len(pending) - completed
        return {
            "status": "partial" if remaining else "complete",
            "new_records": completed,
            "complete": len(run.records) + completed,
            "remaining": remaining,
            "budget_stopped": budget_stopped,
            "accounted_wall_seconds": _past_usage(run)[1],
        }


def _infer_slot(
    root: Path, run: Run, invocation: int, runtime: dict[str, Any], backend: Backend, slot: Slot
) -> None:
    task = run.tasks[slot.task_id]
    arm = next(arm for arm in run.config.arms if arm.arm_id == slot.arm_id)
    key = slot.slot_id
    starts = sum(name.endswith(f"-{key}-start.json") for name in run.events)
    if starts >= 3:
        raise RunBlocked(f"Retry limit reached for {slot.slot_id}")
    _event(root, run, invocation, key, "start", event="started")
    try:
        result = backend.generate(task, slot, arm, run.config)
        start = time.perf_counter()
        verdict = grade(task, result.response)
        verifier_seconds = time.perf_counter() - start
        row = {
            "schema_version": "1.0",
            "status": "complete",
            "slot": asdict(slot),
            "run_sha256": run.run_sha256,
            "task": _task_identity(task, run.config, arm.arm_id),
            "arm": asdict(arm),
            "invocation": invocation,
            "runtime_sha256": sha256(canonical(runtime)),
            "backend": backend.identity,
            "generation": result.record(),
            "verdict": verdict,
            "verifier_seconds": verifier_seconds,
            "finished_utc": utc_now(),
        }
        row["record_sha256"] = sha256(canonical(row))
        run.validate_record(key, row)
        write_json(root / "records" / f"{key}.json", row)
    except (Exception, KeyboardInterrupt) as error:
        frames = [
            {"file": Path(f.filename).name, "line": f.lineno, "function": f.name}
            for f in traceback.extract_tb(error.__traceback__)
        ]
        status = "interrupted" if isinstance(error, KeyboardInterrupt) else "infra_error"
        _event(
            root,
            run,
            invocation,
            key,
            "end",
            event=status,
            error_type=type(error).__name__,
            frames=frames,
        )
        raise
    _event(root, run, invocation, key, "end", event="complete")


def require_complete(run: Run) -> None:
    if len(run.records) != len(run.slots):
        raise RunIncomplete(f"Complete panel required: {len(run.records)}/{len(run.slots)}")
