"""Bounded exports with manifest checks and no extraction of external archives."""

import os
import stat
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from .calibration import PROMPT_MANIFEST
from .codec import canonical, exact_fields, loads, publish, sha256
from .run import EVENT_NAME, FROZEN_CONTENTS, RECORD_NAME, Run, run_files, run_lock

MANIFEST = "MANIFEST.json"
MAX_FILE = 32 * 1024 * 1024
MAX_ARCHIVE_CONTENT = 256 * 1024 * 1024
MAX_MEMBERS = 32_768


def _known(name: str) -> bool:
    return name in {*FROZEN_CONTENTS, "freeze.json", PROMPT_MANIFEST} or bool(
        EVENT_NAME.fullmatch(name) or RECORD_NAME.fullmatch(name)
    )


def export_run(root: Path, out: Path) -> dict:
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(dir=out.parent, prefix=".export-")
    os.close(descriptor)
    pending = Path(name)
    try:
        with run_lock(root), ZipFile(pending, "w", compression=ZIP_DEFLATED) as archive:
            files = run_files(root)
            Run.from_files(files, lambda member: (root / member).read_bytes())
            entries = {}
            total = 0
            for file in files:
                data = (root / file).read_bytes()
                total += len(data)
                if len(data) > MAX_FILE or total > MAX_ARCHIVE_CONTENT:
                    raise ValueError("Run exceeds bounded archive size")
                archive.writestr(file, data)
                entries[file] = {"sha256": sha256(data), "bytes": len(data)}
            archive.writestr(MANIFEST, canonical({"schema_version": "1.0", "files": entries}))
        info = verify_archive(pending)
        publish(pending, out)
        return info
    finally:
        pending.unlink()


def verify_archive(path: Path) -> dict:
    with ZipFile(path) as archive:
        infos = archive.infolist()
        names = [item.filename for item in infos]
        if len(names) > MAX_MEMBERS or len(names) != len({name.casefold() for name in names}):
            raise ValueError("Duplicate or excessive ZIP members")
        if sum(item.file_size for item in infos) > MAX_ARCHIVE_CONTENT:
            raise ValueError("Expanded ZIP exceeds the configured limit")
        sizes = {}
        for item in infos:
            name = item.filename
            mode = stat.S_IFMT(item.external_attr >> 16)
            if (
                (name != MANIFEST and not _known(name))
                or item.is_dir()
                or mode not in {0, stat.S_IFREG}
                or item.file_size > MAX_FILE
            ):
                raise ValueError(f"Unsafe or oversized ZIP member: {name!r}")
            sizes[name] = item.file_size
        if MANIFEST not in sizes:
            raise ValueError("Missing ZIP manifest")
        manifest = loads(archive.read(MANIFEST))
        exact_fields(manifest, {"schema_version", "files"}, "Archive manifest")
        if manifest["schema_version"] != "1.0":
            raise ValueError("Unsupported archive version")
        names.remove(MANIFEST)
        exact_fields(manifest["files"], set(names), "Archive member list")
        for name in names:
            stamp = manifest["files"][name]
            exact_fields(stamp, {"sha256", "bytes"}, "Archive member stamp")
            if stamp["bytes"] != sizes[name] or stamp["sha256"] != sha256(archive.read(name)):
                raise ValueError(f"Archive member hash mismatch: {name}")
        run = Run.from_files(names, archive.read)
        return {
            "verified": True,
            "run_sha256": run.run_sha256,
            "regraded": len(run.records),
            "planned": len(run.slots),
            "complete": len(run.records) == len(run.slots),
        }
