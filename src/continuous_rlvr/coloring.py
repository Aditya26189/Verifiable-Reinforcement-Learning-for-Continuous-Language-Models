"""Exact tasks and verifier for the paired three-coloring pilot."""

from dataclasses import dataclass
from itertools import permutations, product
from pathlib import Path

from .codec import exact_fields, loads, read_json

COLORS = (1, 2, 3)
TRIANGLE = ((1, 2), (1, 3), (2, 3))
Edge = tuple[int, int]
Mode = tuple[int, ...]


def canonical_mode(colors: Mode) -> Mode:
    labels: dict[int, int] = {}
    return tuple(labels.setdefault(color, len(labels) + 1) for color in colors)


@dataclass(frozen=True)
class ColoringTask:
    task_id: str
    vertices: int
    edges: tuple[Edge, ...]

    @property
    def messages(self) -> list[dict[str, str]]:
        edges = ", ".join(f"({u},{v})" for u, v in self.edges)
        return [
            {
                "role": "user",
                "content": (
                    f"Color vertices 1 through {self.vertices} using colors 1, 2, and 3. "
                    "The undirected edges are " + edges + ". The endpoints of every edge "
                    "must have different colors. Vertices 1, 2, and 3 already have colors "
                    f"1, 2, and 3. Return only one JSON array of {self.vertices} integers, "
                    "one color per vertex in vertex order, including the three fixed colors."
                ),
            }
        ]


@dataclass(frozen=True)
class ColoringFamily:
    family_id: str
    difficulty: str
    base: ColoringTask
    switch: ColoringTask
    sham: ColoringTask


def read_families(path: Path) -> list[ColoringFamily]:
    def edge(raw: list[int], vertices: int) -> Edge:
        if (
            not isinstance(raw, list)
            or len(raw) != 2
            or any(type(v) is not int for v in raw)
            or not 1 <= raw[0] < raw[1] <= vertices
        ):
            raise ValueError("Expected an ordered pair of distinct in-range vertices")
        return raw[0], raw[1]

    families = []
    for row in read_json(path):
        exact_fields(
            row,
            {"family_id", "difficulty", "base_edges", "switch_edge", "sham_edge"},
            "Coloring family",
        )
        vertices = {"easy": 6, "intermediate": 7}[row["difficulty"]]
        family_id = row["family_id"]
        base = tuple(edge(pair, vertices) for pair in row["base_edges"])
        switch = edge(row["switch_edge"], vertices)
        sham = edge(row["sham_edge"], vertices)
        if (
            tuple(sorted(set(base))) != base
            or not set(TRIANGLE).issubset(base)
            or switch in base
            or sham in base
            or switch == sham
        ):
            raise ValueError(f"Invalid paired edge sets in {family_id}")
        families.append(
            ColoringFamily(
                family_id,
                row["difficulty"],
                ColoringTask(f"{family_id}-base", vertices, base),
                ColoringTask(f"{family_id}-switch", vertices, tuple(sorted((*base, switch)))),
                ColoringTask(f"{family_id}-sham", vertices, tuple(sorted((*base, sham)))),
            )
        )
    if not families or len({f.family_id for f in families}) != len(families):
        raise ValueError("The coloring panel needs distinct families")
    return families


def grade(task: ColoringTask, response: str) -> tuple[str, Mode | None]:
    try:
        colors = loads(response.encode("utf-8"))
    except (ValueError, RecursionError):
        return "format", None
    if (
        not isinstance(colors, list)
        or len(colors) != task.vertices
        or any(type(color) is not int or color not in COLORS for color in colors)
    ):
        return "format", None
    if tuple(colors[:3]) != COLORS:
        return "fixed-color", None
    if any(colors[u - 1] == colors[v - 1] for u, v in task.edges):
        return "edge-conflict", None
    return "pass", canonical_mode(tuple(colors))


def solve(task: ColoringTask) -> set[Mode]:
    """Enumerate color partitions by assigning vertices in order and pruning conflicts."""
    earlier = [[] for _ in range(task.vertices)]
    for left, right in task.edges:
        earlier[right - 1].append(left - 1)

    def extend(prefix: Mode) -> None:
        if len(prefix) == task.vertices:
            solutions.add(prefix)
            return
        forbidden = {prefix[v] for v in earlier[len(prefix)]}
        for color in COLORS:
            if color not in forbidden:
                extend((*prefix, color))

    solutions: set[Mode] = set()
    extend(COLORS)
    return solutions


def brute_force(task: ColoringTask) -> set[Mode]:
    """Independent full-vector enumeration, quotienting by all six color permutations."""
    relabelings = tuple(permutations(COLORS))
    return {
        min(tuple(order[c - 1] for c in colors) for order in relabelings)
        for colors in product(COLORS, repeat=task.vertices)
        if all(colors[u - 1] != colors[v - 1] for u, v in task.edges)
    }


def graph_shape(task: ColoringTask) -> tuple[int, tuple[Edge, ...]]:
    """Exact unlabeled shape for split exclusion, including isolated vertices."""
    return task.vertices, min(
        tuple(sorted(tuple(sorted((order[u - 1], order[v - 1]))) for u, v in task.edges))
        for order in permutations(range(1, task.vertices + 1))
    )
