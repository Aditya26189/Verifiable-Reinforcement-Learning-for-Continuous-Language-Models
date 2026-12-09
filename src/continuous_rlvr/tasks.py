"""Exact beam families with paired mass-cap interventions."""

import random
import re
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

from . import _beam
from .codec import canonical, exact_fields, integer, loads, sha256

SPEC_KEYS = {"F", "L", "SF", "d_max", "m_max"}
SPLITS = {"fixture", "calibration", "dev", "train", "test"}
GENERATOR = "beam-mass-pairs-v1"
MATERIALS = tuple(_beam.MATERIALS)
DECIMAL = re.compile(r"[0-9]{1,12}(?:\.[0-9]{1,12})?")
WRAPPED_ANSWER_INSTRUCTION = (
    'Return one <answer> block containing a JSON object with exactly "material", '
    '"b_mm", and "h_mm". Any feasible design is accepted.'
)


def _decimal(value: str) -> str:
    if not isinstance(value, str) or not DECIMAL.fullmatch(value) or Fraction(value) <= 0:
        raise ValueError("Expected a positive decimal string in SI units")
    whole, _, fraction = value.partition(".")
    whole = str(int(whole))
    fraction = fraction.rstrip("0")
    return f"{whole}.{fraction}" if fraction else whole


def _prompt(spec: dict[str, str]) -> str:
    return (
        f"Design a rectangular cantilever with tip force {spec['F']} N, length "
        f"{spec['L']} m, safety factor {spec['SF']}, maximum deflection "
        f"{spec['d_max']} m, and maximum mass {spec['m_max']} kg. "
        "Choose integer width b and height h, each from 5 to 200 mm. "
        "Require 0.25 <= b/h <= 4 and L/h >= 5. Compute in SI units. "
        "Check stress 6FL/(b h^2) <= yield/SF and deflection 4FL^3/(E b h^3) "
        "against the limit at both F and 1.05 F. Mass is density * b * h * L. "
        "Materials (E GPa, yield MPa, density kg/m^3) are Al6061-T6 (68.9,276,2700), "
        "Steel-A36 (200,250,7850), SS304 (193,215,8000), Ti6Al4V (113.8,880,4430). "
        + WRAPPED_ANSWER_INSTRUCTION
    )


@dataclass(frozen=True)
class Task:
    task_id: str
    family_id: str
    split: str
    stratum: str
    case: str
    spec: dict[str, str]
    messages: list[dict[str, str]]
    feasible_modes: tuple[str, ...]
    seed: int

    @property
    def beam(self) -> _beam.BeamTask:
        return _beam.BeamTask.from_record(self.spec)

    @property
    def prompt_sha256(self) -> str:
        return sha256(canonical(self.messages))

    @property
    def spec_sha256(self) -> str:
        return sha256(canonical(self.spec))

    def record(self) -> dict[str, Any]:
        row = asdict(self)
        row.pop("seed")
        row["feasible_modes"] = list(self.feasible_modes)
        return {
            **row,
            "schema_version": "1.0",
            "domain": "beam",
            "prompt_sha256": self.prompt_sha256,
            "spec_sha256": self.spec_sha256,
            "generator": {"version": GENERATOR, "seed": self.seed},
            "source": {"id": "procedural-cantilever", "revision": GENERATOR},
        }


def make_task(spec: Any, split: str, stratum: str, case: str, seed: int) -> Task:
    exact_fields(spec, SPEC_KEYS, "Beam spec")
    spec = {key: _decimal(value) for key, value in spec.items()}
    if (
        not all(isinstance(label, str) for label in (split, stratum, case))
        or split not in SPLITS
        or stratum not in {"switch", "sham", "aluminum-removal"}
        or case not in {"base", "tight"}
    ):
        raise ValueError("Invalid beam split, stratum or mass-cap case")
    if stratum == "aluminum-removal" and split != "calibration":
        raise ValueError("Aluminum removal is reserved for calibration")
    integer(seed, "generator seed", 0, 2**63 - 1)
    physics = {key: value for key, value in spec.items() if key != "m_max"}
    family = sha256(canonical(physics))
    case_id = sha256(canonical(spec))
    viable = tuple(
        name
        for name, count in _beam.feasible_counts(_beam.BeamTask.from_record(spec)).items()
        if count
    )
    if not viable:
        raise ValueError("Beam task has no feasible design")
    return Task(
        f"beam:{split}:{case_id}",
        f"beam:{family}",
        split,
        stratum,
        case,
        spec,
        [{"role": "user", "content": _prompt(spec)}],
        viable,
        seed,
    )


def parse_task(row: Any) -> Task:
    if (
        not isinstance(row, dict)
        or not {"spec", "split", "stratum", "case", "generator"} <= row.keys()
    ):
        raise ValueError("Missing beam task fields")
    exact_fields(row["generator"], {"version", "seed"}, "Task generator")
    result = make_task(
        row["spec"], row["split"], row["stratum"], row["case"], row["generator"]["seed"]
    )
    if result.record() != row:
        raise ValueError("Task metadata, hashes, prompt or feasible mode counts differ")
    return result


def validate_panel(tasks: list[Task]) -> None:
    if not tasks:
        raise ValueError("Task panel is empty")
    for attr in ("task_id", "spec_sha256", "prompt_sha256"):
        ids = [getattr(task, attr) for task in tasks]
        if len(ids) != len(set(ids)):
            raise ValueError(f"Duplicate task {attr}")
    families: dict[str, list[Task]] = {}
    for task in tasks:
        families.setdefault(task.family_id, []).append(task)
    for family in families.values():
        pair = {task.case: task for task in family}
        if len(family) != 2 or pair.keys() != {"base", "tight"}:
            raise ValueError("Every family must contain one base and one tight task")
        base, tight = pair["base"], pair["tight"]
        if (base.split, base.stratum, base.seed) != (tight.split, tight.stratum, tight.seed):
            raise ValueError("A family crosses split, generator seed or stratum")
        base_modes, tight_modes = set(base.feasible_modes), set(tight.feasible_modes)
        if Fraction(tight.spec["m_max"]) >= Fraction(base.spec["m_max"]):
            raise ValueError("Tight mass cap must be lower")
        if base.stratum == "switch":
            if "Ti6Al4V" not in base_modes or tight_modes != {"Al6061-T6"} or len(base_modes) < 2:
                raise ValueError("Switch family must remove titanium and preserve aluminum")
        elif base.stratum == "aluminum-removal":
            if not {"Al6061-T6", "Ti6Al4V"} <= base_modes or tight_modes != {"Ti6Al4V"}:
                raise ValueError("Aluminum-removal family must switch from both metals to titanium")
        elif base_modes != tight_modes or len(tight_modes) < 2:
            raise ValueError("Sham controls must retain their feasible modes")


def _fixed(value: Fraction, scale: int) -> str:
    digits = len(str(scale)) - 1
    numerator = (value * scale).numerator // (value * scale).denominator
    return _decimal(f"{numerator // scale}.{numerator % scale:0{digits}d}")


def generate_panel(
    split: str, seed: int, switch_count: int, sham_count: int, *, aluminum_removal_count: int = 0
) -> list[Task]:
    """Sample physics and select constraint pairs using the oracle alone."""
    integer(seed, "generator seed", 0, 2**63 - 1)
    integer(switch_count, "switch families", 0, 64)
    integer(sham_count, "sham families", 0, 64)
    integer(aluminum_removal_count, "aluminum-removal families", 0, 64)
    if aluminum_removal_count and split != "calibration":
        raise ValueError("Aluminum removal is reserved for calibration")
    rng = random.Random(seed)
    tasks = []
    physics_seen = set()
    for stratum, wanted in (
        ("switch", switch_count),
        ("sham", sham_count),
        ("aluminum-removal", aluminum_removal_count),
    ):
        accepted = 0
        for _ in range(200 * wanted):
            if accepted == wanted:
                break
            spec = {
                "F": str(rng.randrange(280, 2401)),
                "L": _fixed(Fraction(rng.randrange(240, 901), 1000), 1000),
                "SF": _fixed(Fraction(rng.randrange(15, 24), 10), 10),
                "d_max": _fixed(Fraction(rng.randrange(1300, 9001), 10**6), 10**6),
                "m_max": "1000",
            }
            key = canonical(spec)
            if key in physics_seen:
                continue
            physics = _beam.BeamTask.from_record(spec)
            designs = {name: _beam.minimum_design(physics, name) for name in MATERIALS}
            if any(design is None for design in designs.values()):
                continue
            masses = {name: _beam.design_mass(physics, design) for name, design in designs.items()}
            al = masses["Al6061-T6"]
            non_al = min(mass for mode, mass in masses.items() if mode != "Al6061-T6")
            if stratum == "switch":
                if non_al <= Fraction(11, 10) * al:
                    continue
                tight = (al + non_al) / 2
                base = Fraction(11, 10) * max(masses["Ti6Al4V"], tight)
            elif stratum == "sham":
                tight = Fraction(11, 10) * max(masses.values())
                base = Fraction(13, 10) * tight
            else:
                ti = masses["Ti6Al4V"]
                non_ti = min(mass for mode, mass in masses.items() if mode != "Ti6Al4V")
                if non_ti <= Fraction(11, 10) * ti:
                    continue
                tight = (ti + non_ti) / 2
                base = Fraction(11, 10) * al
            for case, cap in (("base", base), ("tight", tight)):
                tasks.append(
                    make_task({**spec, "m_max": _fixed(cap, 10**6)}, split, stratum, case, seed)
                )
            physics_seen.add(key)
            accepted += 1
        if accepted != wanted:
            raise ValueError(f"Only generated {accepted} of {wanted} {stratum} families")
    validate_panel(tasks)
    return tasks


def task_bytes(tasks: list[Task]) -> bytes:
    return b"".join(canonical(task.record()) + b"\n" for task in tasks)


def load_panel(path: Path) -> list[Task]:
    tasks = [parse_task(loads(line)) for line in path.read_bytes().splitlines()]
    validate_panel(tasks)
    return tasks


def grade(task: Task, response: str) -> dict[str, Any]:
    verdict = _beam.score(task.beam, response)
    selected = verdict.selected_material
    if not verdict.format_ok:
        failures = ["format"]
    elif not verdict.domain_ok:
        failures = ["domain"]
    else:
        failures = [
            name for name in ("stress", "deflection", "mass") if not getattr(verdict, f"{name}_ok")
        ]
    return {
        "strict_pass": verdict.passed,
        "parse_ok": verdict.format_ok,
        "design": asdict(verdict.design) if verdict.design else None,
        "correct_mode": selected if verdict.passed else None,
        "selected_mode": selected,
        "selected_viable": selected in task.feasible_modes if selected is not None else None,
        "failures": failures,
    }
