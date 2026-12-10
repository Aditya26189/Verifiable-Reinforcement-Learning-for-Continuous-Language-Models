from itertools import permutations
from pathlib import Path

from continuous_rlvr.codec import canonical
from continuous_rlvr.coloring import (
    ColoringTask,
    brute_force,
    canonical_mode,
    grade,
    graph_shape,
    read_families,
    solve,
)

PANEL = (
    Path(__file__).resolve().parents[1]
    / "docs"
    / "EXPERIMENTS"
    / "sigma-coloring-calibration-v1"
    / "families.json"
)


def test_verifier_distinguishes_format_anchor_and_edge_failures():
    task = read_families(PANEL)[0].base
    witness = min(solve(task))
    text = canonical(witness).decode()
    assert grade(task, f"\n{text} ") == ("pass", witness)
    for invalid in (
        f"```json\n{text}\n```",
        f"{text}{text}",
        f"{text} done",
        "[1,2,3,2,true,3]",
        "[1,2,3,2,1.0,3]",
        "[1,2,3,2,2]",
        "[1,2,3,2,4,3]",
        "[1,2,3,2,NaN,3]",
    ):
        assert grade(task, invalid) == ("format", None)
    assert grade(task, "[2,1,3,2,1,3]") == ("fixed-color", None)
    assert grade(task, "[1,2,3,1,1,3]") == ("edge-conflict", None)


def test_panel_exact_modes_and_matched_edge_changes():
    families = read_families(PANEL)
    assert [f.difficulty for f in families] == ["easy"] * 3 + ["intermediate"] * 3
    shapes = set()
    for family in families:
        base, switch, sham = family.base, family.switch, family.sham
        modes = {t.task_id: solve(t) for t in (base, switch, sham)}
        for task in (base, switch, sham):
            assert modes[task.task_id] == brute_force(task)
            assert graph_shape(task) not in shapes
            shapes.add(graph_shape(task))
            for mode in modes[task.task_id]:
                assert grade(task, canonical(mode).decode()) == ("pass", mode)
                for relabel in permutations((1, 2, 3)):
                    assert canonical_mode(tuple(relabel[c - 1] for c in mode)) == mode
        assert modes[base.task_id] == modes[sham.task_id]
        assert modes[switch.task_id] < modes[base.task_id]
        assert (len(modes[base.task_id]), len(modes[switch.task_id])) == (
            (4, 2) if family.difficulty == "easy" else (6, 2)
        )
        (switch_edge,) = set(switch.edges) - set(base.edges)
        (sham_edge,) = set(sham.edges) - set(base.edges)
        assert len(set(switch_edge) & set(sham_edge)) == 1
        assert sum(v <= 3 for v in switch_edge) == sum(v <= 3 for v in sham_edge)
        degrees = [
            sorted(sum(v in edge for edge in base.edges) for v in change)
            for change in (switch_edge, sham_edge)
        ]
        assert sum(abs(a - b) for a, b in zip(*degrees)) <= 1


def test_independent_solver_detects_unsatisfiability_and_graph_renaming():
    edges = ((1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4))
    impossible = ColoringTask("impossible", 4, edges)
    assert solve(impossible) == brute_force(impossible) == set()
    task = read_families(PANEL)[-1].base
    permutation = (4, 2, 1, 3, 7, 6, 5)
    renamed = ColoringTask(
        "renamed",
        7,
        tuple(
            sorted(tuple(sorted((permutation[u - 1], permutation[v - 1]))) for u, v in task.edges)
        ),
    )
    assert graph_shape(task) == graph_shape(renamed)
