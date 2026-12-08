"""Exact arithmetic for the rectangular cantilever benchmark."""

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import json
from math import ceil, floor
import re


MIN_MM = 5
MAX_MM = 200
LOAD_MARGIN = Fraction(21, 20)
ANSWER = re.compile(r"<answer>(.*?)</answer>", re.DOTALL)


@dataclass(frozen=True)
class Material:
    modulus_pa: int
    yield_pa: int
    density: int


MATERIALS = {
    "Al6061-T6": Material(68_900_000_000, 276_000_000, 2_700),
    "Steel-A36": Material(200_000_000_000, 250_000_000, 7_850),
    "SS304": Material(193_000_000_000, 215_000_000, 8_000),
    "Ti6Al4V": Material(113_800_000_000, 880_000_000, 4_430),
}


@dataclass(frozen=True)
class BeamTask:
    force_n: Fraction
    length_m: Fraction
    safety_factor: Fraction
    deflection_m: Fraction
    mass_kg: Fraction

    def __post_init__(self):
        if min(self.force_n, self.length_m, self.safety_factor, self.deflection_m, self.mass_kg) <= 0:
            raise ValueError("Beam parameters must all be positive.")

    @classmethod
    def from_record(cls, instance):
        return cls(*(Fraction(str(instance[key])) for key in ("F", "L", "SF", "d_max", "m_max")))


@dataclass(frozen=True)
class Design:
    material: str
    width: int
    height: int


@dataclass(frozen=True)
class Verdict:
    format_ok: bool = False
    design: Design | None = None
    domain_ok: bool = False
    stress_ok: bool = False
    deflection_ok: bool = False
    mass_ok: bool = False
    selected_material: str | None = None

    @property
    def passed(self):
        return self.domain_ok and self.stress_ok and self.deflection_ok and self.mass_ok

    @property
    def partial_checks(self):
        return sum((self.stress_ok, self.deflection_ok, self.mass_ok)) if self.domain_ok else 0

    @property
    def reward_tenths(self):
        """Binary and shaped total rewards, each with the same format bonus."""
        format_bonus = int(self.format_ok)
        binary = 10 * int(self.passed)
        shaped = binary if self.passed else 2 * self.partial_checks
        return binary + format_bonus, shaped + format_bonus


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate answer key.")
        result[key] = value
    return result


def _reject_constant(token):
    raise ValueError(f"Invalid numeric literal {token}.")


def _dimension(value):
    if type(value) is int and MIN_MM <= value <= MAX_MM:
        return value
    if isinstance(value, Decimal) and MIN_MM <= value <= MAX_MM and value == value.to_integral_value():
        return int(value)
    return None


def score(task, response):
    blocks = ANSWER.findall(response)
    if len(blocks) != 1:
        return Verdict()
    try:
        record = json.loads(blocks[0], parse_float=Decimal, parse_constant=_reject_constant,
                            object_pairs_hook=_unique_object)
    except (ValueError, ArithmeticError, RecursionError):
        return Verdict()
    if not isinstance(record, dict) or record.keys() != {"material", "b_mm", "h_mm"}:
        return Verdict()
    material = record["material"]
    width, height = (_dimension(record[key]) for key in ("b_mm", "h_mm"))
    if not isinstance(material, str) or material not in MATERIALS:
        return Verdict(format_ok=True)
    if width is None or height is None:
        return Verdict(format_ok=True, selected_material=material)
    return grade_design(task, Design(material, width, height))


def grade_design(task, design):
    width, height = design.width, design.height
    domain_ok = (MIN_MM <= width <= MAX_MM and MIN_MM <= height <= MAX_MM
                 and 5 * height <= 1_000 * task.length_m and height <= 4 * width and width <= 4 * height)
    if not domain_ok:
        return Verdict(format_ok=True, design=design, selected_material=design.material)
    material = MATERIALS[design.material]
    width_m, height_m = Fraction(width, 1_000), Fraction(height, 1_000)
    force = LOAD_MARGIN * task.force_n
    stress_ok = 6 * force * task.length_m * task.safety_factor <= material.yield_pa * width_m * height_m**2
    deflection_ok = 4 * force * task.length_m**3 <= material.modulus_pa * task.deflection_m * width_m * height_m**3
    mass_ok = design_mass(task, design) <= task.mass_kg
    return Verdict(format_ok=True, design=design, domain_ok=True, stress_ok=stress_ok,
                   deflection_ok=deflection_ok, mass_ok=mass_ok, selected_material=design.material)


def design_mass(task, design):
    return Fraction(MATERIALS[design.material].density * design.width * design.height, 10**6) * task.length_m


def width_bounds(task, material_name):
    """Yield height, the domain width interval, and inclusive physics bounds."""
    material = MATERIALS[material_name]
    force = LOAD_MARGIN * task.force_n
    stress_floor = 6 * force * task.length_m * task.safety_factor * 10**9 / material.yield_pa
    deflection_floor = 4 * force * task.length_m**3 * 10**12 / (material.modulus_pa * task.deflection_m)
    mass_ceiling = task.mass_kg * 10**6 / (material.density * task.length_m)
    max_height = min(MAX_MM, floor(1_000 * task.length_m / 5))
    for height in range(MIN_MM, max_height + 1):
        low = max(MIN_MM, (height + 3) // 4)
        high = min(MAX_MM, 4 * height)
        yield height, low, high, ceil(stress_floor / height**2), ceil(deflection_floor / height**3), floor(mass_ceiling / height)


def minimum_design(task, material_name):
    """Find the lightest shape passing stress and deflection, ignoring the mass cap."""
    choices = (Design(material_name, max(low, stress, deflection), height)
               for height, low, high, stress, deflection, _ in width_bounds(task, material_name)
               if max(low, stress, deflection) <= high)
    return min(choices, key=lambda design: (design.width * design.height, design.height), default=None)


def feasible_counts(task):
    """Count every feasible integer design per material by summing width intervals."""
    return {name: sum(max(0, min(high, mass) - max(low, stress, deflection) + 1)
                      for _, low, high, stress, deflection, mass in width_bounds(task, name))
            for name in MATERIALS}
