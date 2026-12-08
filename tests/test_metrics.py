import pytest

from continuous_rlvr.metrics import mode_metrics, paired_interval, pass_at_k


def test_exact_pass_and_pair_estimators():
    assert pass_at_k(4, 2, 2) == pytest.approx(5 / 6)
    assert pass_at_k(4, 2, 1) == 0.5
    assert pass_at_k(4, 4, 1) == 1
    assert pass_at_k(4, 0, 4) == 0
    with pytest.raises(ValueError, match="k must be"):
        pass_at_k(2, 1, 3)
    modes = mode_metrics(4, {"a": 2, "b": 1})
    assert modes["conditional_diversity"] == pytest.approx(2 / 3)
    assert modes["correct_distinct_pair"] == pytest.approx(1 / 3)
    assert mode_metrics(4, {"a": 1})["conditional_diversity"] is None
    assert mode_metrics(4, {})["correct_distinct_pair"] == 0


def test_family_bootstrap_keeps_pairs_and_flags_degeneracy():
    data = {"f1": ("switch", (1, 0)), "f2": ("switch", (0, 1))}
    actual = paired_interval(data, 20261208, 250)
    assert actual["delta"] == 0.5
    assert actual["task_count"] == 4
    assert actual["family_count"] == 2
    assert actual["ci95_pointwise"] == [0.5, 0.5]
    assert actual["degenerate"]
    assert actual == paired_interval(dict(reversed(list(data.items()))), 20261208, 250)
    assert paired_interval({"f1": ("sham", (1, 1))}, 20261208, 250)["ci95_pointwise"] is None
