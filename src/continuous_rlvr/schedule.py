"""Frozen draw order and independently derived sample seeds."""

from dataclasses import dataclass

from .codec import canonical, sha256
from .config import Config
from .tasks import Task


@dataclass(frozen=True)
class Slot:
    arm_id: str
    task_id: str
    sample_index: int
    seed: int
    slot_id: str


def schedule(config: Config, tasks: list[Task]) -> list[Slot]:
    splits = {task.split for task in tasks}
    permitted = {
        "fixture": {"fixture"},
        "smoke": {"fixture"},
        "calibration": {"calibration"},
        "diagnostic": {"dev", "calibration"},
    }[config.purpose]
    if len(splits) != 1 or not splits <= permitted:
        raise ValueError("Use a single panel with the appropriate split for this experiment")
    arms = sorted(arm.arm_id for arm in config.arms)
    draws = []
    for sample in range(config.samples_per_task):
        for ix, task in enumerate(tasks):
            order = arms if (ix + sample) % 2 == 0 else arms[::-1]
            for arm in order:
                key = [arm, task.task_id, sample]
                slot_id = sha256(canonical(key))
                seed = int(sha256(canonical([config.seed, *key]))[:16], 16) % 2**63
                draws.append(Slot(arm, task.task_id, sample, seed, slot_id))
    if len({slot.seed for slot in draws}) != len(draws):
        raise ValueError("Sampler seed collision in frozen schedule")
    return draws
