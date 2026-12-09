"""Stage a private, single-GPU notebook from the exact local source commit."""

import argparse
import base64
import hashlib
import json
import re
import subprocess
from pathlib import Path
from textwrap import dedent

INCLUDE = (
    "src/continuous_rlvr",
    "configs/smoke/sigma.json",
    "requirements-gpu.txt",
    "scripts/run_sigma_smoke.py",
    "docs/EXPERIMENTS/sigma-instruct-smoke-v1/protocol.md",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-id", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--allocation-seconds", type=int, default=3600)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9_-]+/verifier-rl-[a-z0-9-]+", args.kernel_id):
        parser.error("Use the Verifier-RL project account and notebook prefix")
    if not 600 <= args.allocation_seconds <= 3600:
        parser.error("--allocation-seconds must be between 600 and 3600")
    root = Path(__file__).resolve().parents[1]
    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True)
    if status:
        parser.error("Stage from a clean committed research tree")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    bundle = subprocess.check_output(["git", "archive", "--format=zip", "HEAD", *INCLUDE], cwd=root)
    encoded = base64.b64encode(bundle).decode("ascii")
    digest = hashlib.sha256(bundle).hexdigest()
    source = dedent(f"""\
        import base64, hashlib, importlib.metadata, io, json, os, subprocess, sys, time, zipfile
        from pathlib import Path, PurePosixPath

        began = time.monotonic()
        bundle = base64.b64decode({encoded!r}, validate=True)
        if hashlib.sha256(bundle).hexdigest() != {digest!r}:
            raise ValueError("Sigma source bundle digest changed")
        root = Path("/kaggle/temp/sigma-source")
        root.mkdir(parents=True)
        with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
            for member in archive.infolist():
                name = PurePosixPath(member.filename)
                if name.is_absolute() or ".." in name.parts or "\\\\" in member.filename:
                    raise ValueError("Unsafe source bundle path")
            archive.extractall(root)
        os.environ["CRL_BUNDLED_COMMIT"] = {commit!r}
        sys.path.insert(0, str(root / "src"))
        from continuous_rlvr.provenance import runtime_identity

        runtime = runtime_identity(probe_gpu=True)
        print("SIGMA_ACCELERATOR_RECEIPT " + json.dumps(runtime, sort_keys=True), flush=True)
        import torch
        if torch.cuda.device_count() != 1 or not torch.cuda.is_bf16_supported(including_emulation=False):
            raise RuntimeError("This notebook requires one native-BF16 CUDA GPU")
        if torch.__version__.split("+")[0] != "2.11.0":
            raise RuntimeError("The preinstalled Torch differs from the frozen stack")
        try:
            transformers_version = importlib.metadata.version("transformers")
        except importlib.metadata.PackageNotFoundError:
            transformers_version = None
        if transformers_version != "5.17.0":
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", str(root / "requirements-gpu.txt")],
                check=True, timeout=600,
            )
        remaining = {args.allocation_seconds - 100} - int(time.monotonic() - began)
        subprocess.run([
            sys.executable, str(root / "scripts/run_sigma_smoke.py"),
            "--snapshot", "/kaggle/temp/sigma-snapshot",
            "--out", "/kaggle/working/sigma-smoke",
            "--wall-seconds", str(remaining),
        ], check=True, timeout=max(1, remaining))
        """)
    notebook = {
        "cells": [
            {
                "cell_type": "code",
                "id": "bounded-smoke",
                "metadata": {},
                "source": source.splitlines(True),
                "outputs": [],
                "execution_count": None,
            }
        ],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    meta = {
        "id": args.kernel_id,
        "title": "Verifier RL Sigma Instruct BF16 smoke",
        "code_file": "sigma-smoke.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": True,
        "enable_internet": True,
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
    }
    args.out.mkdir(parents=True)
    for name, value in (("sigma-smoke.ipynb", notebook), ("kernel-metadata.json", meta)):
        (args.out / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {"source_commit": commit, "bundle_sha256": digest, "notebook_id": args.kernel_id}
        )
    )


if __name__ == "__main__":
    main()
