"""Command line entry point."""

import argparse
import json
from pathlib import Path
from zipfile import BadZipFile

from .archive import export_run, verify_archive
from .codec import sha256, write_bytes, write_json
from .config import Config
from .evaluate import evaluate, markdown
from .generation import RunBlocked, RunIncomplete
from .provenance import local_inputs, preflight
from .run import Run, infer, plan, prepare
from .tasks import SPLITS, generate_panel, load_panel, task_bytes, validate_panel


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="crl", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="inspect environment without loading a model")
    doctor.add_argument("--out", type=Path)
    doctor.add_argument("--config", type=Path)
    doctor.add_argument("--snapshot", type=Path)
    fetch = commands.add_parser(
        "fetch-sigma", help="download and verify the pinned public snapshot"
    )
    fetch.add_argument("--out", type=Path, required=True)
    fetch.add_argument("--dry-run", action="store_true")
    inventory = commands.add_parser("inventory", help="hash files in an input directory")
    inventory.add_argument("--inputs", type=Path, required=True)
    inventory.add_argument("--out", type=Path, required=True)
    data = commands.add_parser("data", help="create a solver-validated task panel")
    data_command = data.add_subparsers(dest="data_command", required=True)
    build = data_command.add_parser("prepare")
    build.add_argument("--split", choices=sorted(SPLITS), required=True)
    build.add_argument("--seed", type=int, required=True)
    build.add_argument("--switch-families", type=int, required=True)
    build.add_argument("--sham-families", type=int, required=True)
    build.add_argument("--aluminum-removal-families", type=int, default=0)
    build.add_argument("--out", type=Path, required=True)
    build.add_argument("--dry-run", action="store_true")
    audit = data_command.add_parser("audit", help="check canonical overlap across frozen panels")
    audit.add_argument("--panels", type=Path, nargs="+", required=True)
    scheduler = commands.add_parser("schedule", help="freeze a run directory")
    scheduler.add_argument("--config", type=Path, required=True)
    scheduler.add_argument("--tasks", type=Path, required=True)
    scheduler.add_argument("--protocol", type=Path, required=True)
    scheduler.add_argument("--out", type=Path, required=True)
    scheduler.add_argument("--dry-run", action="store_true")
    runner = commands.add_parser("infer", help="complete scheduled slots")
    runner.add_argument("--run-dir", type=Path, required=True)
    runner.add_argument("--max-new-records", type=int, default=0)
    runner.add_argument("--resume", action="store_true")
    runner.add_argument("--dry-run", action="store_true")
    runner.add_argument("--snapshot", type=Path)
    for name in ("evaluate", "report", "export"):
        command = commands.add_parser(name)
        command.add_argument("--run-dir", type=Path, required=True)
        if name != "evaluate":
            command.add_argument("--out", type=Path, required=True)
    verify = commands.add_parser("verify", help="validate a run ZIP and independently regrade")
    verify.add_argument("--archive", type=Path, required=True)
    return parser


def _execute(args: argparse.Namespace) -> tuple[dict | list, int]:
    if args.command == "doctor":
        result = preflight()
        status = 0
        if args.config:
            config = Config.read(args.config)
            result["experiment_id"] = config.experiment_id
            if config.purpose != "fixture":
                from .sigma import require_ready

                try:
                    require_ready(config, result["runtime"], args.snapshot)
                except RunBlocked as error:
                    result.update(status="BLOCKED_GPU", reason=str(error))
                    status = 4
                else:
                    result["status"] = "READY_TO_PROBE"
        if args.out:
            write_json(args.out, result)
        return result, status
    if args.command == "fetch-sigma":
        from .sigma import SIGMA_REPO, SIGMA_REVISION, SNAPSHOT_HASHES, fetch_snapshot

        if not args.dry_run:
            fetch_snapshot(args.out)
        return {"repo": SIGMA_REPO, "revision": SIGMA_REVISION, "files": SNAPSHOT_HASHES}, 0
    if args.command == "inventory":
        entries = local_inputs(args.inputs)
        write_json(args.out, entries)
        return entries, 0
    if args.command == "data" and args.data_command == "audit":
        tasks = [task for panel in args.panels for task in load_panel(panel)]
        validate_panel(tasks)
        splits = {
            split: sum(task.split == split for task in tasks)
            for split in sorted({task.split for task in tasks})
        }
        return {
            "tasks": len(tasks),
            "families": len(tasks) // 2,
            "splits": splits,
            "disjoint": True,
        }, 0
    if args.command == "data" and args.data_command == "prepare":
        tasks = generate_panel(
            args.split,
            args.seed,
            args.switch_families,
            args.sham_families,
            aluminum_removal_count=args.aluminum_removal_families,
        )
        data = task_bytes(tasks)
        if not args.dry_run:
            write_bytes(args.out, data)
        return {"tasks": len(tasks), "families": len(tasks) // 2, "tasks_sha256": sha256(data)}, 0
    if args.command == "schedule":
        config = Config.read(args.config)
        tasks = load_panel(args.tasks)
        protocol = args.protocol.read_bytes()
        files, slots = plan(config, tasks, protocol)
        if not args.dry_run:
            prepare(args.out, config, tasks, protocol)
        return {
            "slots": len(slots),
            "tasks": len(tasks),
            "files": {name: sha256(raw) for name, raw in files.items()},
            "config": config.raw,
            "max_context_tokens": config.max_context_tokens,
        }, 0
    if args.command == "infer":
        if args.dry_run:
            run = Run.open(args.run_dir)
            return {
                "slots": len(run.slots),
                "complete": len(run.records),
                "config": run.config.raw,
            }, 0
        result = infer(args.run_dir, args.max_new_records, args.resume, args.snapshot)
        return result, 3 if result.get("budget_stopped") else 0
    if args.command in {"evaluate", "report"}:
        summary = evaluate(Run.open(args.run_dir))
        if args.command == "report":
            args.out.mkdir(parents=True)
            write_json(args.out / "summary.json", summary)
            write_bytes(args.out / "report.md", markdown(summary).encode("utf-8"))
            return {
                "report": str(args.out),
                "regraded": summary["complete"],
                "synthetic": summary["synthetic"],
            }, 0
        return summary, 0
    if args.command == "export":
        return export_run(args.run_dir, args.out), 0
    return verify_archive(args.archive), 0


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        result, code = _execute(args)
        print(json.dumps(result, indent=2, allow_nan=False))
    except RunBlocked as error:
        parser.exit(4, f"crl: {error}\n")
    except RunIncomplete as error:
        parser.exit(3, f"crl: {error}\n")
    except (ValueError, OSError, BadZipFile) as error:
        parser.exit(2, f"crl: {error}\n")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
