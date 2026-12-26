#!/usr/bin/env python3
"""Safe user-scoped configuration backups with validated restore staging.

This module never writes into live configuration paths during restore. It
extracts into a private staging directory and emits a manifest for review.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tarfile
import tempfile
import time
from pathlib import Path, PurePosixPath
from typing import Any

from core.paths import STATE_DIR

HOME = Path.home().resolve()
BACKUP_DIR = STATE_DIR / "backups" / "config"
MAX_FILES = 20_000
MAX_TOTAL_BYTES = 2 * 1024 * 1024 * 1024
MAX_MEMBER_BYTES = 512 * 1024 * 1024


class BackupError(RuntimeError):
    """A backup or restore staging operation failed safely."""


def _allowed_source(path: Path) -> Path:
    candidate = path.expanduser()
    if not candidate.is_absolute():
        candidate = HOME / candidate
    resolved = candidate.resolve(strict=True)
    if resolved == HOME or HOME not in resolved.parents:
        raise BackupError("Only paths inside the current user's home directory can be backed up")
    if not resolved.is_dir():
        raise BackupError("Backup source must be a directory")
    return resolved


def _safe_name(value: str) -> str:
    name = "".join(ch for ch in value if ch.isalnum() or ch in "-_.")[:64].strip(".")
    if not name or name in {".", ".."}:
        raise BackupError("Backup name must contain letters or numbers")
    return name


def _digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def create_backup(source: str | Path, name: str | None = None) -> dict[str, Any]:
    root = _allowed_source(Path(source))
    label = _safe_name(name or root.name)
    BACKUP_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(BACKUP_DIR, 0o700)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    target = BACKUP_DIR / f"{label}-{stamp}.tar.gz"
    if target.exists():
        raise BackupError("A backup with this timestamp already exists")

    files: list[dict[str, Any]] = []
    total = 0
    with tempfile.NamedTemporaryFile(prefix=".yujruu-backup-", suffix=".tmp", dir=BACKUP_DIR, delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        with tarfile.open(temp_path, "w:gz") as archive:
            for current, dirs, filenames in os.walk(root, followlinks=False):
                dirs[:] = sorted(d for d in dirs if not (Path(current) / d).is_symlink())
                for filename in sorted(filenames):
                    path = Path(current) / filename
                    if path.is_symlink() or not path.is_file():
                        continue
                    relative = path.relative_to(root)
                    size = path.stat().st_size
                    total += size
                    if len(files) >= MAX_FILES or total > MAX_TOTAL_BYTES or size > MAX_MEMBER_BYTES:
                        raise BackupError("Backup exceeds the configured safety limits")
                    archive.add(path, arcname=relative.as_posix(), recursive=False)
                    files.append({"path": relative.as_posix(), "size": size, "sha256": _digest(path)})
        os.chmod(temp_path, 0o600)
        os.replace(temp_path, target)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise

    manifest = {
        "schemaVersion": 1,
        "name": label,
        "createdAt": stamp,
        "source": str(root).replace(str(HOME), "~", 1),
        "archive": target.name,
        "fileCount": len(files),
        "totalBytes": total,
        "files": files,
    }
    manifest_path = target.with_suffix(target.suffix + ".json")
    fd, temporary_manifest = tempfile.mkstemp(prefix=".manifest-", suffix=".tmp", dir=BACKUP_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(manifest, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary_manifest, 0o600)
        os.replace(temporary_manifest, manifest_path)
    except Exception:
        try:
            os.unlink(temporary_manifest)
        except FileNotFoundError:
            pass
        raise
    return {"archive": str(target), "manifest": str(manifest_path), "fileCount": len(files), "totalBytes": total}


def list_backups() -> list[dict[str, Any]]:
    if not BACKUP_DIR.is_dir():
        return []
    items = []
    for manifest_path in sorted(BACKUP_DIR.glob("*.tar.gz.json")):
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            archive = BACKUP_DIR / data["archive"]
            if archive.is_file() and data.get("schemaVersion") == 1:
                items.append({
                    "name": data["name"],
                    "createdAt": data["createdAt"],
                    "archive": str(archive),
                    "manifest": str(manifest_path),
                    "fileCount": int(data["fileCount"]),
                    "totalBytes": int(data["totalBytes"]),
                })
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return items


def stage_restore(archive_path: str | Path) -> dict[str, Any]:
    archive = Path(archive_path).expanduser().resolve(strict=True)
    if not archive.is_file() or archive.suffixes[-2:] != [".tar", ".gz"]:
        raise BackupError("Restore source must be a .tar.gz backup archive")
    if archive.parent != BACKUP_DIR.resolve():
        raise BackupError("Restore archive must be inside the managed backup directory")

    stage_root = STATE_DIR / "restore-staging"
    stage_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(stage_root, 0o700)
    staging = Path(tempfile.mkdtemp(prefix="restore-", dir=stage_root))
    extracted: list[dict[str, Any]] = []
    total = 0
    try:
        with tarfile.open(archive, "r:gz") as bundle:
            members = bundle.getmembers()
            if len(members) > MAX_FILES:
                raise BackupError("Archive contains too many entries")
            for member in members:
                relative = PurePosixPath(member.name)
                if relative.is_absolute() or not relative.parts or any(part in {"", ".", ".."} for part in relative.parts):
                    raise BackupError("Archive contains an unsafe path")
                if not member.isfile() or member.issym() or member.islnk():
                    raise BackupError("Archive contains unsupported filesystem entries")
                if member.size < 0 or member.size > MAX_MEMBER_BYTES:
                    raise BackupError("Archive member exceeds the size limit")
                total += member.size
                if total > MAX_TOTAL_BYTES:
                    raise BackupError("Archive exceeds the total size limit")
                destination = staging.joinpath(*relative.parts)
                destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                source = bundle.extractfile(member)
                if source is None:
                    raise BackupError("Could not read an archive entry")
                with source, destination.open("xb") as output:
                    shutil.copyfileobj(source, output, length=1024 * 1024)
                os.chmod(destination, 0o600)
                extracted.append({"path": relative.as_posix(), "size": member.size, "sha256": _digest(destination)})
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise

    return {
        "status": "staged-for-review",
        "stagingDirectory": str(staging),
        "fileCount": len(extracted),
        "totalBytes": total,
        "files": extracted,
        "warning": "No live files were changed. Review the staged files before any manual restore.",
    }
