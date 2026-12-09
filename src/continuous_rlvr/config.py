"""Strictly resolved inference settings."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .codec import exact_fields, integer, read_json

SIGMA_REPO = "nvidia/Nemotron-Labs-Sigma-3B-instruct"
SIGMA_REVISION = "82ec3a7ae90ae4b9d50311ae9cc055202b7d0f30"
ID_PATTERN = re.compile(r"[a-z][a-z0-9-]{0,63}")
CALIBRATION_WRAPPED = "wrapped-v1"
CALIBRATION_BARE_JSON = "bare-json-v1"
# These are the audited card presets. The bare generate() defaults are different.
SIGMA_PRESETS: dict[str, dict[str, Any]] = {
    "card-ddim-32": {
        "sampler": "ddim",
        "time_schedule": "log_snr",
        "steps": 32,
        "block_length": 32,
        "guidance_scale": 3.0,
        "score_temp": 0.3,
    },
    "card-ddim-16": {
        "sampler": "ddim",
        "time_schedule": "log_snr",
        "steps": 16,
        "block_length": 32,
        "guidance_scale": 3.0,
        "score_temp": 0.4,
    },
}


@dataclass(frozen=True)
class Arm:
    arm_id: str
    backend: str
    repo_id: str
    revision: str
    device: str
    dtype: str
    setting: str

    @classmethod
    def parse(cls, value: Any) -> "Arm":
        exact_fields(value, set(cls.__annotations__), "Arm")
        if not all(isinstance(item, str) for item in value.values()):
            raise ValueError("Arm fields must be strings")
        arm = cls(**value)
        if not ID_PATTERN.fullmatch(arm.arm_id):
            raise ValueError("Invalid arm identifier")
        if arm.backend == "mock":
            if (arm.repo_id, arm.revision, arm.device, arm.dtype) != (
                "builtin/beam-fixture",
                "mock-v1",
                "cpu",
                "none",
            ) or arm.setting not in {"balanced", "concentrated"}:
                raise ValueError("Invalid mock arm metadata or setting")
        elif arm.backend == "sigma_native":
            if (arm.repo_id, arm.revision) != (SIGMA_REPO, SIGMA_REVISION):
                raise ValueError("Sigma requires the audited immutable checkpoint")
            if (
                arm.device != "cuda:0"
                or arm.dtype != "bfloat16"
                or arm.setting not in SIGMA_PRESETS
            ):
                raise ValueError(
                    "Sigma requires cuda:0, native BF16 and a reviewed sampling preset"
                )
        else:
            raise ValueError(f"Unsupported backend {arm.backend!r}")
        return arm


@dataclass(frozen=True)
class Config:
    experiment_id: str
    purpose: str
    seed: int
    arms: tuple[Arm, ...]
    max_new_tokens: int
    max_context_tokens: int
    samples_per_task: int
    wall_seconds_cap: int
    ks: tuple[int, ...]
    bootstrap_seed: int
    bootstrap_replicates: int
    raw: dict[str, Any]

    @classmethod
    def parse(cls, row: Any) -> "Config":
        exact_fields(
            row,
            {
                "schema_version",
                "experiment_id",
                "purpose",
                "seed",
                "arms",
                "sampling",
                "budget",
                "analysis",
            },
            "Config",
        )
        if row["schema_version"] != "1.0":
            raise ValueError("Unsupported config version")
        if not isinstance(row["experiment_id"], str) or not ID_PATTERN.fullmatch(
            row["experiment_id"]
        ):
            raise ValueError("Invalid experiment identifier")
        seed = integer(row["seed"], "run seed", 0, 2**63 - 1)
        if not isinstance(row["arms"], list) or not 1 <= len(row["arms"]) <= 2:
            raise ValueError("Provide one or two inference arms")
        arms = tuple(Arm.parse(item) for item in row["arms"])
        if len({arm.arm_id for arm in arms}) != len(arms):
            raise ValueError("Duplicate arm")
        backends = {arm.backend for arm in arms}
        if (row["purpose"], backends) not in [
            ("fixture", {"mock"}),
            ("smoke", {"sigma_native"}),
            ("calibration", {"sigma_native"}),
            ("diagnostic", {"sigma_native"}),
        ]:
            raise ValueError("Incompatible experiment purpose and backends")
        if row["purpose"] == "calibration" and (
            {arm.arm_id for arm in arms} != {CALIBRATION_WRAPPED, CALIBRATION_BARE_JSON}
            or any(arm.setting != "card-ddim-32" for arm in arms)
        ):
            raise ValueError("Calibration requires the wrapped and bare-JSON arms at DDIM-32")
        sampling = row["sampling"]
        exact_fields(
            sampling,
            {"max_new_tokens", "max_context_tokens", "batch_size", "samples_per_task"},
            "Sampling",
        )
        integer(sampling["batch_size"], "batch size", 1, 1)
        new = integer(sampling["max_new_tokens"], "output cap", 1, 4096)
        context = integer(sampling["max_context_tokens"], "context cap", new + 1, 4096)
        samples = integer(sampling["samples_per_task"], "samples per task", 1, 64)
        if "sigma_native" in backends and new % 32:
            raise ValueError("Sigma output cap must be a whole number of 32-token blocks")
        budget = row["budget"]
        exact_fields(budget, {"wall_seconds_cap", "max_cost_usd"}, "Budget")
        smoke = row["purpose"] == "smoke"
        seconds = integer(
            budget["wall_seconds_cap"], "wall cap seconds", 1, 3600 if smoke else 36000
        )
        integer(budget["max_cost_usd"], "cost cap USD", 0, 0)
        analysis = row["analysis"]
        exact_fields(analysis, {"ks", "bootstrap_seed", "bootstrap_replicates"}, "Analysis")
        ks = analysis["ks"]
        if (
            not isinstance(ks, list)
            or not ks
            or any(type(k) is not int or k not in {1, 2, 4, 8, 16} or k > samples for k in ks)
            or ks != sorted(set(ks))
            or ks[0] != 1
        ):
            raise ValueError("ks must be increasing, include one, and fit the sample count")
        return cls(
            row["experiment_id"],
            row["purpose"],
            seed,
            arms,
            new,
            context,
            samples,
            seconds,
            tuple(ks),
            integer(analysis["bootstrap_seed"], "bootstrap seed", 0, 2**63 - 1),
            integer(analysis["bootstrap_replicates"], "bootstrap replicates", 1, 100_000),
            row,
        )

    @classmethod
    def read(cls, path: Path) -> "Config":
        return cls.parse(read_json(path))
