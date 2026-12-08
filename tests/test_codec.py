import pytest

from continuous_rlvr import codec
from continuous_rlvr.codec import canonical, loads, read_json, write_json


def test_canonical_json_and_strict_parser():
    assert canonical({"z": 1, "a": "μ"}) == '{"a":"μ","z":1}'.encode()
    with pytest.raises(ValueError, match="Duplicate JSON key"):
        loads(b'{"a":1,"a":2}')
    with pytest.raises(ValueError, match="Invalid JSON number"):
        loads(b'{"a":NaN}')
    with pytest.raises(ValueError):
        canonical({"a": float("inf")})


def test_atomic_immutable_publish(scratch):
    path = scratch / "row.json"
    write_json(path, {"answer": 1})
    with pytest.raises(FileExistsError):
        write_json(path, {"answer": 2})
    assert read_json(path) == {"answer": 1}
    assert list(scratch.iterdir()) == [path]


def test_failed_atomic_publication_leaves_no_record(scratch, monkeypatch):
    def fail(*_):
        raise OSError("simulated publication error")

    monkeypatch.setattr(codec, "publish", fail)
    with pytest.raises(OSError, match="simulated"):
        write_json(scratch / "row.json", {"answer": 1})
    assert list(scratch.iterdir()) == []
