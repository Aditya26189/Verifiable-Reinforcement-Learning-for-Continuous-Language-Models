from pathlib import Path

import pytest

from continuous_rlvr.config import Config
from continuous_rlvr.generation import RunBlocked
from continuous_rlvr.sigma import completion_info, require_ready, verify_snapshot


def test_eos_token_11_and_wasted_tail():
    result = completion_info([2, 18, 19, 11, 40, 50], {1, 2, 11})
    assert result == ([2, 18, 19], 3, 2, 2)
    assert completion_info([19, 20], {11}) == ([19, 20], None, 0, 2)


def test_t4_preflight_refuses_before_any_model_import():
    config = Config.read(Path(__file__).resolve().parents[1] / "configs" / "smoke" / "sigma.json")
    t4 = {"devices": [{"name": "Tesla T4", "native_bfloat16": False}]}
    with pytest.raises(RunBlocked, match="Tesla T4"):
        require_ready(config, t4, None)


def test_unreviewed_remote_python_refused(scratch):
    (scratch / "unknown.py").write_text("unreviewed", encoding="utf-8")
    with pytest.raises(ValueError, match="Unexpected Python"):
        verify_snapshot(scratch)
