"""Canonical UTF-8 JSON and immutable file publication."""

import hashlib
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def canonical(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"Duplicate JSON key {key!r}")
        value[key] = item
    return value


def _nonfinite(value: str) -> None:
    raise ValueError(f"Invalid JSON number {value}")


def loads(data: bytes) -> Any:
    return json.loads(data.decode("utf-8"), object_pairs_hook=_object, parse_constant=_nonfinite)


def read_json(path: Path) -> Any:
    return loads(path.read_bytes())


def publish(staged: Path, target: Path) -> None:
    """Publish a complete file atomically and fail if the name already exists."""
    os.link(staged, target)


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(dir=path.parent, prefix=".partial-")
    staged = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        publish(staged, path)
    finally:
        staged.unlink()


def write_json(path: Path, value: Any) -> None:
    write_bytes(path, canonical(value) + b"\n")


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def exact_fields(value: Any, expected: set[str], label: str) -> None:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    if value.keys() != expected:
        raise ValueError(
            f"{label} fields differ: missing={sorted(expected - value.keys())}, "
            f"unexpected={sorted(value.keys() - expected)}"
        )


def integer(value: Any, label: str, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{label} must be an integer in [{low}, {high}]")
    return value
