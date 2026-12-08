"""Regraded task-macro metrics and paired constraint-change diagnostics."""

from collections import Counter, defaultdict
from statistics import mean
from typing import Any

from .metrics import mode_metrics, paired_interval, pass_at_k, quantile
from .run import Run, require_complete
from .tasks import grade


def _groups(run: Run) -> dict[tuple[str, str], list[dict[str, Any]]]:
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for key, slot in run.slots.items():
        groups[slot.arm_id, slot.task_id].append(run.records[key])
    return groups


def _average(values: list[float | None]) -> float | None:
    defined = [value for value in values if value is not None]
    return mean(defined) if defined else None


def _metrics(run: Run, arm: str, task_id: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    task = run.tasks[task_id]
    verdicts = [row["verdict"] for row in rows]
    n = len(rows)
    modes = Counter(verdict["correct_mode"] for verdict in verdicts if verdict["strict_pass"])
    selected = Counter(verdict["selected_mode"] or "unextractable" for verdict in verdicts)
    valid = sum(verdict["selected_viable"] is True for verdict in verdicts)
    invalid = sum(verdict["selected_viable"] is False for verdict in verdicts)
    result = mode_metrics(n, modes)
    failed = Counter(failure for verdict in verdicts for failure in verdict["failures"])
    return {
        "arm": arm,
        "task_id": task_id,
        "family_id": task.family_id,
        "stratum": task.stratum,
        "case": task.case,
        "ti_feasible": "Ti6Al4V" in task.feasible_modes,
        "samples": n,
        **result,
        **{f"pass@{k}": pass_at_k(n, result["correct"], k) for k in run.config.ks},
        "mode_coverage": result["distinct_modes"] / len(task.feasible_modes),
        "selected": dict(selected),
        "viable_selection": valid / n,
        "infeasible_selection": invalid / n,
        "extractable_selection": (valid + invalid) / n,
        "infeasible_given_extractable": invalid / (valid + invalid) if valid + invalid else None,
        "strict_given_viable": result["correct"] / valid if valid else None,
        "failures": dict(failed),
    }


def _macro(rows: list[dict[str, Any]], ks: tuple[int, ...]) -> dict[str, Any]:
    names = [
        *(f"pass@{k}" for k in ks),
        "conditional_diversity",
        "correct_distinct_pair",
        "mode_coverage",
        "viable_selection",
        "infeasible_selection",
        "extractable_selection",
        "infeasible_given_extractable",
        "strict_given_viable",
    ]
    return {
        "tasks": len(rows),
        "samples": sum(row["samples"] for row in rows),
        "strict_passes": sum(row["correct"] for row in rows),
        "conditional_diversity_eligible": sum(
            row["conditional_diversity"] is not None for row in rows
        ),
        **{name: _average([row[name] for row in rows]) for name in names},
    }


def _compute(rows: list[dict[str, Any]]) -> dict[str, Any]:
    samples = [row["generation"] for row in rows]
    wall = sorted(result["wall_seconds"] for result in samples)
    tokens = [
        result["completion_tokens"] for result in samples if result["completion_tokens"] is not None
    ]
    peaks = [
        result["peak_allocated_bytes"]
        for result in samples
        if result["peak_allocated_bytes"] is not None
    ]
    reserved = [
        result["peak_reserved_bytes"]
        for result in samples
        if result["peak_reserved_bytes"] is not None
    ]
    nfe = [result["nfe"] for result in samples if result["nfe"] is not None]
    calls = [result["encoder_calls"] for result in samples if result["encoder_calls"] is not None]
    cuda = sorted(result["cuda_ms"] for result in samples if result["cuda_ms"] is not None)
    return {
        "wall_seconds_total": sum(wall),
        "wall_seconds_p50": quantile(wall, 0.5),
        "wall_seconds_p95": quantile(wall, 0.95),
        "cuda_ms_p50": quantile(cuda, 0.5) if cuda else None,
        "cuda_ms_p95": quantile(cuda, 0.95) if cuda else None,
        "verifier_seconds_total": sum(row["verifier_seconds"] for row in rows),
        "completion_tokens_per_second": sum(tokens) / sum(wall) if tokens else None,
        "peak_allocated_bytes": max(peaks, default=None),
        "peak_reserved_bytes": max(reserved, default=None),
        "nfe_total": sum(nfe) if nfe else None,
        "encoder_calls_total": sum(calls) if calls else None,
        "cap_terminations": sum(result["stop_reason"] == "cap" for result in samples),
        "eos_terminations": sum(result["stop_reason"] == "eos" for result in samples),
    }


def _counterfactuals(run: Run, arm: str, groups: dict) -> dict[str, Any]:
    families: dict[str, dict[str, str]] = defaultdict(dict)
    for task in run.tasks.values():
        families[task.family_id][task.case] = task.task_id
    summaries: dict[str, Counter] = defaultdict(Counter)
    for pair in families.values():
        for before, after in (("base", "tight"), ("tight", "base")):
            source, target = run.tasks[pair[before]], run.tasks[pair[after]]
            stats = summaries[f"{source.stratum}/{before}-to-{after}"]
            for old, new in zip(
                groups[arm, source.task_id], groups[arm, target.task_id], strict=True
            ):
                old_v, new_v = old["verdict"], new["verdict"]
                regrade = grade(target, old["generation"]["response"])
                invalidated = old_v["strict_pass"] and not regrade["strict_pass"]
                stats.update(
                    {
                        "paired_draws": 1,
                        "started_correct": int(old_v["strict_pass"]),
                        "correct_invalidated": int(invalidated),
                        "new_correct_after_invalidation": int(invalidated and new_v["strict_pass"]),
                        "both_extractable": int(all(v["selected_mode"] for v in (old_v, new_v))),
                        "material_changed": int(
                            all(v["selected_mode"] for v in (old_v, new_v))
                            and old_v["selected_mode"] != new_v["selected_mode"]
                        ),
                    }
                )
    return {name: dict(counts) for name, counts in sorted(summaries.items())}


def evaluate(run: Run) -> dict[str, Any]:
    require_complete(run)
    groups = _groups(run)
    tasks = [_metrics(run, arm, task, rows) for (arm, task), rows in groups.items()]
    by_arm = {}
    for arm in run.config.arms:
        selected = [row for row in tasks if row["arm"] == arm.arm_id]
        by_arm[arm.arm_id] = {
            **_macro(selected, run.config.ks),
            "strata": {
                name: _macro(
                    [row for row in selected if row["ti_feasible"] == feasible], run.config.ks
                )
                for name, feasible in (("ti-feasible", True), ("ti-infeasible", False))
            },
            "compute": _compute(
                [
                    row
                    for rows in groups.values()
                    for row in rows
                    if row["slot"]["arm_id"] == arm.arm_id
                ]
            ),
            "counterfactuals": _counterfactuals(run, arm.arm_id, groups),
        }
    contrasts = {}
    label = None
    if len(run.config.arms) == 2:
        first, second = [arm.arm_id for arm in run.config.arms]
        label = f"{second} minus {first}"
        lookup = {(row["arm"], row["task_id"]): row for row in tasks}
        for metric in [*(f"pass@{k}" for k in run.config.ks), "correct_distinct_pair"]:
            if any(row[metric] is None for row in tasks):
                continue
            paired: dict[str, tuple[str, list[float]]] = {}
            for task_id, task in run.tasks.items():
                delta = lookup[second, task_id][metric] - lookup[first, task_id][metric]
                paired.setdefault(task.family_id, (task.stratum, []))[1].append(delta)
            contrasts[metric] = paired_interval(
                paired,
                run.config.bootstrap_seed,
                run.config.bootstrap_replicates,
            )
    statuses = Counter(event["event"] for event in run.events.values())
    interrupted = sum(
        name.endswith("-start.json")
        and "-run-" not in name
        and name.removesuffix("-start.json") + "-end.json" not in run.events
        for name in run.events
    )
    return {
        "schema_version": "1.0",
        "analysis_revision": "paired-beam-v1",
        "run_sha256": run.run_sha256,
        "commit": run.freeze["source"]["commit"],
        "purpose": run.config.purpose,
        "synthetic": run.config.purpose == "fixture",
        "complete": len(run.records),
        "planned": len(run.slots),
        "infra_errors": statuses["infra_error"],
        "interrupted": statuses["interrupted"] + interrupted,
        "per_arm": by_arm,
        "per_task": tasks,
        "paired_contrast": label,
        "paired_pointwise_intervals": contrasts,
    }


def markdown(summary: dict[str, Any]) -> str:
    label = "Synthetic CPU fixture" if summary["synthetic"] else "Inference evaluation"
    lines = [
        f"# {label}",
        "",
        f"Regraded **{summary['complete']}/{summary['planned']}** scheduled slots.",
        "",
        "| Arm | Tasks | Draws | Pass@1 | Correct distinct pair | Conditional eligibility |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, stats in summary["per_arm"].items():
        pair = stats["correct_distinct_pair"]
        pair_text = "—" if pair is None else f"{pair:.2%}"
        lines.append(
            f"| {name} | {stats['tasks']} | {stats['samples']} | {stats['pass@1']:.2%} | "
            f"{pair_text} | {stats['conditional_diversity_eligible']} |"
        )
    if summary["paired_contrast"]:
        lines.extend(["", f"Paired contrast uses {summary['paired_contrast']}."])
        for metric, effect in summary["paired_pointwise_intervals"].items():
            interval = effect["ci95_pointwise"]
            bounds = (
                "interval unavailable"
                if interval is None
                else f"95% pointwise [{interval[0]:+.2%}, {interval[1]:+.2%}]"
            )
            lines.append(
                f"- {metric} {effect['delta']:+.2%}, {bounds}, {effect['family_count']} families."
            )
    lines.extend(
        [
            "",
            "The JSON gives task-level denominators, failure counts, counterfactual regrades and runtime.",
            "",
            f"Frozen run digest `{summary['run_sha256']}`.",
            "",
        ]
    )
    return "\n".join(lines)
