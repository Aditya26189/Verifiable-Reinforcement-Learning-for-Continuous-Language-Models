"""Finite-sample mode metrics and paired family-bootstrap intervals."""

import math
import random
from collections.abc import Mapping, Sequence
from statistics import mean
from typing import Any

from .codec import integer


def pass_at_k(n: int, c: int, k: int) -> float:
    integer(n, "sample count", 1, 2**63 - 1)
    integer(c, "success count", 0, n)
    integer(k, "k", 1, n)
    return 1 - math.comb(n - c, k) / math.comb(n, k)


def mode_metrics(n: int, mode_counts: Mapping[str, int]) -> dict[str, Any]:
    integer(n, "sample count", 1, 2**63 - 1)
    c = sum(integer(count, "mode count", 1, n) for count in mode_counts.values())
    integer(c, "success count", 0, n)
    correct_pairs = c * (c - 1)
    distinct_pairs = correct_pairs - sum(count * (count - 1) for count in mode_counts.values())
    return {
        "correct": c,
        "mode_counts": dict(sorted(mode_counts.items())),
        "distinct_modes": len(mode_counts),
        "conditional_diversity": distinct_pairs / correct_pairs if c >= 2 else None,
        "correct_distinct_pair": distinct_pairs / (n * (n - 1)) if n >= 2 else None,
    }


def quantile(ordered: Sequence[float], fraction: float) -> float:
    if not ordered or not 0 <= fraction <= 1:
        raise ValueError("Quantile requires values and a fraction in [0, 1]")
    position = (len(ordered) - 1) * fraction
    lo = math.floor(position)
    return ordered[lo] + (position - lo) * (ordered[math.ceil(position)] - ordered[lo])


def paired_interval(
    families: Mapping[str, tuple[str, Sequence[float]]],
    seed: int,
    replicates: int,
) -> dict[str, Any]:
    """Resample families within strata and retain every task in each draw."""
    integer(replicates, "bootstrap replicates", 1, 100_000)
    if not families or any(not deltas for _, deltas in families.values()):
        raise ValueError("Paired contrast requires nonempty family deltas")
    strata: dict[str, list[tuple[float, int]]] = {}
    for _, (stratum, values) in sorted(families.items()):
        strata.setdefault(stratum, []).append((sum(values), len(values)))
    if any(not math.isfinite(total) for group in strata.values() for total, _ in group):
        raise ValueError("Nonfinite paired task delta")
    effect = mean(delta for _, values in families.values() for delta in values)
    eligible = all(len(group) >= 2 for group in strata.values())
    low = high = None
    if eligible:
        rng = random.Random(seed)
        boot = []
        groups = [strata[name] for name in sorted(strata)]
        for _ in range(replicates):
            picked = [value for group in groups for value in rng.choices(group, k=len(group))]
            boot.append(sum(total for total, _ in picked) / sum(count for _, count in picked))
        boot.sort()
        low, high = quantile(boot, 0.025), quantile(boot, 0.975)
    return {
        "delta": effect,
        "ci95_pointwise": [low, high] if eligible else None,
        "task_count": sum(len(values) for _, values in families.values()),
        "family_count": len(families),
        "families_by_stratum": {s: len(g) for s, g in strata.items()},
        "degenerate": low == high if eligible else None,
    }
