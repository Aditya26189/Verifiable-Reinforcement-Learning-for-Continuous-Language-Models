from dataclasses import replace
from fractions import Fraction

import pytest

from continuous_rlvr import _beam
from continuous_rlvr.tasks import (
    generate_panel,
    grade,
    load_panel,
    parse_task,
    task_bytes,
    validate_panel,
)


@pytest.fixture(scope="module")
def panel():
    return generate_panel("fixture", 20261208, 2, 1)


def test_exact_boundary_and_solver_parity():
    task = _beam.BeamTask(
        Fraction(25), Fraction(1, 10), Fraction(2), Fraction(1, 1000), Fraction(1)
    )
    result = _beam.feasible_counts(task)
    for name in _beam.MATERIALS:
        count = sum(
            _beam.grade_design(task, _beam.Design(name, width, height)).passed
            for height in range(5, 21)
            for width in range(5, 81)
        )
        assert count == result[name]
    design = _beam.Design("Al6061-T6", 12, 15)
    cap = Fraction(2700 * 12 * 15, 10**7)
    assert _beam.design_mass(task, design) == cap
    assert _beam.grade_design(replace(task, mass_kg=cap), design).passed
    assert not _beam.grade_design(replace(task, mass_kg=cap - Fraction(1, 10**12)), design).mass_ok
    assert not _beam.grade_design(task, _beam.Design("Al6061-T6", 5, 21)).domain_ok
    assert not _beam.grade_design(task, _beam.Design("Al6061-T6", 21, 5)).domain_ok


def test_verified_modes_and_strict_answers(panel):
    task = next(t for t in panel if t.stratum == "switch" and t.case == "tight")
    assert task.feasible_modes == ("Al6061-T6",)
    design = _beam.minimum_design(task.beam, "Al6061-T6")
    answer = (
        f'<answer>{{"material":"Al6061-T6","b_mm":{design.width},"h_mm":{design.height}}}</answer>'
    )
    assert grade(task, answer)["correct_mode"] == "Al6061-T6"
    assert grade(task, answer + answer)["failures"] == ["format"]
    assert grade(task, answer.replace('"h_mm":', '"h_mm":5,"h_mm":'))["failures"] == ["format"]
    for invalid in ("false", "5.5", "NaN", "1e200"):
        changed = answer.replace(f'"b_mm":{design.width}', f'"b_mm":{invalid}')
        assert not grade(task, changed)["strict_pass"]
    wrong_material = grade(task, answer.replace("Al6061-T6", "Ti6Al4V"))
    assert wrong_material["selected_viable"] is False
    assert not wrong_material["strict_pass"]
    assert (
        "deflection"
        in grade(task, '<answer>{"material":"Al6061-T6","b_mm":5,"h_mm":5}</answer>')["failures"]
    )


def test_panel_roundtrip_and_family_separation(panel, scratch):
    path = scratch / "tasks.jsonl"
    path.write_bytes(task_bytes(panel))
    assert load_panel(path) == panel
    assert generate_panel("fixture", 20261208, 2, 1) == panel
    with pytest.raises(ValueError, match="Duplicate task"):
        validate_panel(panel + panel)
    with pytest.raises(ValueError, match="crosses split"):
        validate_panel([replace(panel[0], split="test"), *panel[1:]])
    row = panel[0].record()
    row["feasible_modes"] = []
    with pytest.raises(ValueError, match="feasible mode"):
        parse_task(row)


def test_aluminum_removal_is_certified_and_calibration_only():
    base, tight = generate_panel("calibration", 2026120901, 0, 0, aluminum_removal_count=1)
    assert {"Al6061-T6", "Ti6Al4V"} <= set(base.feasible_modes)
    counts = _beam.feasible_counts(tight.beam)
    assert counts["Al6061-T6"] == 0 and counts["Ti6Al4V"] > 0
    assert tight.feasible_modes == ("Ti6Al4V",)
    assert base.family_id == tight.family_id
    assert parse_task(tight.record()) == tight
    with pytest.raises(ValueError, match="reserved for calibration"):
        generate_panel("dev", 2026120901, 0, 0, aluminum_removal_count=1)
