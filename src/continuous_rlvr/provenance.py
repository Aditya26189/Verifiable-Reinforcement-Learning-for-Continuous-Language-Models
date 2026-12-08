"""Code identity and preflight checks without model loading."""

import importlib.metadata
import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .codec import canonical, file_sha256, sha256


def code_fingerprint() -> str:
    package = Path(__file__).parent
    files = {file.name: file_sha256(file) for file in sorted(package.glob("*.py"))}
    return sha256(canonical(files))


def source_identity() -> dict[str, Any]:
    package = Path(__file__).resolve().parent
    root = package.parent.parent
    commit = os.environ.get("CRL_BUNDLED_COMMIT")
    if commit and (len(commit) != 40 or any(c not in "0123456789abcdef" for c in commit)):
        raise ValueError("CRL_BUNDLED_COMMIT must identify an exact source commit")
    external = commit is not None
    dirty = None
    if (root / ".git").exists():
        head = (
            subprocess.run(
                ["git", "rev-parse", "--verify", "HEAD"],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            ).stdout.strip()
            or None
        )
        status = subprocess.run(
            ["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True, check=True
        ).stdout
        if external and (commit != head or status):
            raise ValueError("Bundled commit disagrees with the source checkout")
        commit, dirty = head, bool(status)
    return {
        "commit": commit,
        "dirty": dirty,
        "bundled_commit": external,
        "package_sha256": code_fingerprint(),
    }


def runtime_identity(probe_gpu: bool) -> dict[str, Any]:
    runtime: dict[str, Any] = {
        "python": platform.python_version(),
        "os": platform.system(),
        "machine": platform.machine(),
        "cpu": platform.processor(),
    }
    if not probe_gpu:
        return runtime
    for name in (
        "torch",
        "transformers",
        "accelerate",
        "safetensors",
        "tokenizers",
        "huggingface-hub",
    ):
        try:
            runtime[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            runtime[name] = None
    runtime["cuda"] = None
    runtime["devices"] = []
    if runtime["torch"] is None:
        return runtime
    try:
        import torch
    except (ImportError, OSError) as error:
        runtime["torch_import_error"] = str(error)
        return runtime
    runtime["cuda"] = torch.version.cuda
    if torch.cuda.is_available():
        runtime["cudnn"] = torch.backends.cudnn.version()
        runtime["sigma_allows_cudnn_sdpa"] = os.environ.get("SIGMA_HF_ALLOW_CUDNN_SDPA") == "1"
        for index in range(torch.cuda.device_count()):
            properties = torch.cuda.get_device_properties(index)
            with torch.cuda.device(index):
                # Older Torch accepted emulated BF16 here. Require both the
                # compute capability and Torch's native check.
                bf16 = properties.major >= 8 and torch.cuda.is_bf16_supported(
                    including_emulation=False
                )
            runtime["devices"].append(
                {
                    "index": index,
                    "name": properties.name,
                    "compute": [properties.major, properties.minor],
                    "bytes": properties.total_memory,
                    "native_bfloat16": bf16,
                }
            )
    return runtime


def local_inputs(root: Path) -> list[dict[str, Any]]:
    if not root.is_dir():
        raise ValueError(f"Input directory is unavailable: {root}")
    files = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Symlink in input inventory: {path.name}")
        if path.is_file():
            files.append(
                {
                    "path": path.relative_to(root).as_posix(),
                    "bytes": path.stat().st_size,
                    "sha256": file_sha256(path),
                }
            )
    return files


def preflight() -> dict[str, Any]:
    return {
        "runtime": runtime_identity(probe_gpu=True),
        "free_disk_bytes": shutil.disk_usage(Path.cwd()).free,
        "source": source_identity(),
    }
