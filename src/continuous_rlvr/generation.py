"""Backend result boundary and deterministic synthetic backend."""

from dataclasses import asdict, dataclass
from random import Random
from time import perf_counter
from typing import Any, Protocol

from . import _beam
from .codec import canonical, exact_fields, integer
from .config import SIGMA_PRESETS, Arm, Config
from .schedule import Slot
from .tasks import Task


class RunBlocked(RuntimeError):
    """An unavailable resource or a gate prevents real execution."""


class RunIncomplete(RuntimeError):
    """The planned panel has unfinished slots."""


@dataclass(frozen=True)
class Generation:
    rendered_prompt: str
    prompt_ids: list[int] | None
    raw_token_ids: list[int] | None
    response: str
    raw_response: str
    stop_reason: str
    eos_index: int | None
    completion_tokens: int | None
    wasted_tokens: int | None
    nfe: int | None
    encoder_calls: int | None
    cuda_ms: float | None
    peak_allocated_bytes: int | None
    peak_reserved_bytes: int | None
    wall_seconds: float

    def record(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def parse(cls, row: Any, config: Config, arm: Arm) -> "Generation":
        exact_fields(row, set(cls.__annotations__), "Generation")
        result = cls(**row)
        if not all(
            isinstance(value, str)
            for value in (
                result.rendered_prompt,
                result.response,
                result.raw_response,
                result.stop_reason,
            )
        ):
            raise ValueError("Generation text fields must be strings")
        canonical(row)  # Also reject infinite or NaN measurements.
        if type(result.wall_seconds) not in {int, float} or result.wall_seconds <= 0:
            raise ValueError("Generation time must be positive")
        hardware_fields = (
            result.prompt_ids,
            result.raw_token_ids,
            result.eos_index,
            result.completion_tokens,
            result.wasted_tokens,
            result.nfe,
            result.encoder_calls,
            result.cuda_ms,
            result.peak_allocated_bytes,
            result.peak_reserved_bytes,
        )
        if arm.backend == "mock":
            if (
                result.stop_reason != "synthetic"
                or result.response != result.raw_response
                or any(value is not None for value in hardware_fields)
            ):
                raise ValueError("Mock records cannot contain device measurements")
            return result
        for field in (result.prompt_ids, result.raw_token_ids):
            if not isinstance(field, list) or not field:
                raise ValueError("Sigma records require both token sequences")
            for token in field:
                integer(token, "Sigma token ID", 0, 131071)
        length = len(result.raw_token_ids)
        if (
            length != config.max_new_tokens
            or len(result.prompt_ids) + length > config.max_context_tokens
        ):
            raise ValueError("Native output or context length disagrees with the frozen caps")
        eos_index = next((i for i, token in enumerate(result.raw_token_ids) if token == 11), None)
        if result.eos_index != eos_index or result.stop_reason != (
            "eos" if eos_index is not None else "cap"
        ):
            raise ValueError("Inconsistent tokenizer EOS record")
        expected_waste = length - eos_index - 1 if eos_index is not None else 0
        if result.wasted_tokens != expected_waste:
            raise ValueError("Inconsistent token waste count")
        integer(result.completion_tokens, "completion tokens", 0, length - expected_waste)
        integer(result.nfe, "denoiser evaluations", 1, 65536)
        integer(result.encoder_calls, "encoder calls", result.nfe, 65536)
        preset = SIGMA_PRESETS[arm.setting]
        blocks = config.max_new_tokens // preset["block_length"]
        expected_nfe = blocks * (preset["steps"] + 1) * 2
        if result.nfe != expected_nfe or result.encoder_calls != expected_nfe + blocks:
            raise ValueError("Native evaluator count differs from the frozen CFG and block budget")
        integer(result.peak_allocated_bytes, "peak allocation", 1, 2**63 - 1)
        integer(
            result.peak_reserved_bytes, "peak reservation", result.peak_allocated_bytes, 2**63 - 1
        )
        if type(result.cuda_ms) not in {float, int} or result.cuda_ms < 0:
            raise ValueError("Invalid synchronized CUDA timer")
        return result


class Backend(Protocol):
    identity: dict[str, Any]

    def generate(self, task: Task, slot: Slot, arm: Arm, config: Config) -> Generation:
        """Draw and record a single independent completion."""


class MockBackend:
    identity = {
        "implementation": "mock-v1",
        "synthetic": True,
        "native_continuous": False,
        "ar_only": False,
        "trace_replay": False,
        "differentiable": False,
    }

    def generate(self, task: Task, slot: Slot, arm: Arm, config: Config) -> Generation:
        start = perf_counter()
        rng = Random(slot.seed)
        draw = rng.randrange(5)
        if draw == 0:
            response = "No answer."
        else:
            mode = rng.choice(task.feasible_modes) if arm.setting == "balanced" else "Ti6Al4V"
            design = _beam.minimum_design(task.beam, mode)
            if design is None:
                raise ValueError("Fixture has no admissible design for the mock material")
            response = (
                "<answer>"
                + canonical(
                    {
                        "material": mode,
                        "b_mm": 5 if draw == 1 else design.width,
                        "h_mm": design.height,
                    }
                ).decode("utf-8")
                + "</answer>"
            )
        return Generation(
            task.messages[0]["content"],
            None,
            None,
            response,
            response,
            "synthetic",
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            max(perf_counter() - start, 1e-9),
        )
