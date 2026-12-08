"""Run the bounded GPU smoke through the same CLI used on CPU."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from time import monotonic


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--wall-seconds", type=int, default=3600)
    args = parser.parse_args()
    if not 180 <= args.wall_seconds <= 3600:
        parser.error("--wall-seconds must be between 180 and 3600")
    started = monotonic()
    deadline = started + args.wall_seconds
    reserve = min(300, args.wall_seconds // 4)
    root = Path(__file__).resolve().parents[1]
    out, snapshot = args.out.resolve(), args.snapshot.resolve()
    out.mkdir(parents=True)
    env = {**os.environ, "PYTHONPATH": str(root / "src")}
    config = root / "configs/smoke/sigma.json"
    protocol = root / "docs/EXPERIMENTS/sigma-instruct-smoke-v1/protocol.md"
    panel, run = out / "tasks.jsonl", out / "run"
    archive = out / "sigma_smoke.zip"

    def cli(*parts: str | Path, seconds_left: float, capture: bool = False):
        if seconds_left <= 1:
            raise TimeoutError("Sigma smoke reached the compute deadline")
        return subprocess.run(
            [sys.executable, "-m", "continuous_rlvr.cli", *map(str, parts)],
            cwd=root,
            env=env,
            text=True,
            encoding="utf-8",
            check=True,
            timeout=seconds_left,
            capture_output=capture,
        )

    def execute(*parts):
        return cli(*parts, seconds_left=deadline - monotonic() - reserve)

    exit_code = 0
    try:
        result = cli(
            "doctor",
            "--out",
            out / "preflight.json",
            seconds_left=deadline - monotonic() - reserve,
            capture=True,
        )
        # Check hardware and the declared stack before spending time downloading.
        sys.path.insert(0, str(root / "src"))
        from continuous_rlvr.generation import RunBlocked
        from continuous_rlvr.sigma import check_hardware

        try:
            check_hardware(json.loads(result.stdout)["runtime"])
        except RunBlocked as error:
            print(f"BLOCKED_GPU {error}")
            exit_code = 4
            return exit_code
        execute("fetch-sigma", "--out", snapshot)
        execute("doctor", "--config", config, "--snapshot", snapshot)
        execute(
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
            panel,
        )
        execute(
            "schedule", "--config", config, "--tasks", panel, "--protocol", protocol, "--out", run
        )
        execute("infer", "--run-dir", run, "--snapshot", snapshot, "--max-new-records", "2")
        execute("export", "--run-dir", run, "--out", out / "sigma_smoke_partial.zip")
        execute("infer", "--run-dir", run, "--snapshot", snapshot, "--resume")
        execute("report", "--run-dir", run, "--out", out / "report")
    except subprocess.CalledProcessError as error:
        print(f"Sigma smoke step exited with status {error.returncode}")
        exit_code = error.returncode
    except (subprocess.TimeoutExpired, TimeoutError):
        print("Sigma smoke stopped at the wall-clock deadline")
        exit_code = 3
    finally:
        if (run / "freeze.json").is_file():
            try:
                cli(
                    "export",
                    "--run-dir",
                    run,
                    "--out",
                    archive,
                    seconds_left=deadline - monotonic(),
                )
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired, TimeoutError):
                print(
                    "Final export failed. Committed records and any earlier partial archive remain."
                )
                exit_code = exit_code or 3
        (out / "allocation-receipt.json").write_text(
            json.dumps(
                {
                    "script_wall_seconds": monotonic() - started,
                    "script_wall_seconds_cap": args.wall_seconds,
                    "export_reserve_seconds": reserve,
                    "status": exit_code,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
