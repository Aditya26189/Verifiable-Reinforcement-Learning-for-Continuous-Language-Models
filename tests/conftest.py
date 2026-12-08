import shutil
from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest


@pytest.fixture
def scratch() -> Iterator[Path]:
    # Windows managed workspaces can deny the sandbox token access to
    # directories made with pytest's 0o700 mode. Inherit the workspace ACL.
    root = (Path(__file__).resolve().parents[1] / "runs").resolve()
    root.mkdir(exist_ok=True)
    path = root / f"test-{uuid4().hex}"
    path.mkdir()
    try:
        yield path
    finally:
        if path.resolve().parent == root:
            shutil.rmtree(path)
