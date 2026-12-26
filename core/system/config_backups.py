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
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime()) + f"-{time.time_ns() % 1_000_000_000:09d}"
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
        os.link(temp_path, target, follow_symlinks=False)
        temp_path.unlink()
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
        os.link(temporary_manifest, manifest_path, follow_symlinks=False)
        os.unlink(temporary_manifest)
    except Exception:
        try:
            os.unlink(temporary_manifest)
        except FileNotFoundError:
            pass
        target.unlink(missing_ok=True)
        raise
    return {"archive": str(target), "manifest": str(manifest_path), "fileCount": len(files), "totalBytes": total}


def list_backups() -> list[dict[str, Any]]:
    if not BACKUP_DIR.is_dir():
        return []
    items = []
    for manifest_path in sorted(BACKUP_DIR.glob("*.tar.gz.json")):
        try:
            if manifest_path.is_symlink():
                continue
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                continue

            archive_name = data.get("archive")
            name = data.get("name")
            created_at = data.get("createdAt")
            file_count = data.get("fileCount")
            total_bytes = data.get("totalBytes")
            if (
                not isinstance(archive_name, str)
                or Path(archive_name).name != archive_name
                or archive_name in {"", ".", ".."}
                or not isinstance(name, str)
                or not name
                or not isinstance(created_at, str)
                or type(file_count) is not int
                or file_count < 0
                or type(total_bytes) is not int
                or total_bytes < 0
            ):
                continue

            archive = BACKUP_DIR / archive_name
            if (
                archive.is_file()
                and not archive.is_symlink()
                and archive.resolve(strict=True).parent == BACKUP_DIR.resolve()
                and type(data.get("schemaVersion")) is int
                and data.get("schemaVersion") == 1
            ):
                items.append({
                    "name": name,
                    "createdAt": created_at,
                    "archive": str(archive),
                    "manifest": str(manifest_path),
                    "fileCount": file_count,
                    "totalBytes": total_bytes,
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


def apply_staged_restore(staging_directory: str | Path, destination_directory: str | Path, confirmed: bool = False) -> dict[str, Any]:
    """Merge staged regular files into a home directory with pre-backup and rollback."""
    if confirmed is not True:
        raise BackupError("Explicit restore confirmation is required")
    stage_root = (STATE_DIR / "restore-staging").resolve()
    staging = Path(staging_directory).expanduser().resolve(strict=True)
    if stage_root not in staging.parents or not staging.is_dir():
        raise BackupError("Restore staging directory is not managed by Yujruu OS")

    destination = Path(destination_directory).expanduser()
    if not destination.is_absolute():
        destination = HOME / destination
    parent = destination.parent.resolve(strict=True)
    if parent != HOME and HOME not in parent.parents:
        raise BackupError("Restore destination must be a directory inside the current user's home")
    destination = parent / destination.name
    if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
        raise BackupError("Restore destination must be a regular directory, not a symlink")
    if destination == HOME:
        raise BackupError("Restoring over the entire home directory is not allowed")

    staged_files: list[tuple[Path, PurePosixPath]] = []
    total = 0
    for current, dirs, filenames in os.walk(staging, followlinks=False):
        dirs[:] = sorted(name for name in dirs if not (Path(current) / name).is_symlink())
        for filename in sorted(filenames):
            source = Path(current) / filename
            if source.is_symlink() or not source.is_file():
                raise BackupError("Staging contains an unsupported filesystem entry")
            relative = PurePosixPath(source.relative_to(staging).as_posix())
            if relative.is_absolute() or any(part in {"", ".", ".."} for part in relative.parts):
                raise BackupError("Staging contains an unsafe path")
            total += source.stat().st_size
            if len(staged_files) >= MAX_FILES or total > MAX_TOTAL_BYTES:
                raise BackupError("Staged restore exceeds safety limits")
            staged_files.append((source, relative))

    if not staged_files:
        return {"status": "nothing-to-restore", "restoredFiles": 0}

    for _, relative in staged_files:
        current = destination
        for part in relative.parts[:-1]:
            current = current / part
            if current.is_symlink():
                raise BackupError("Restore destination contains a symlink")
        target = destination.joinpath(*relative.parts)
        if target.exists() and (target.is_symlink() or not target.is_file()):
            raise BackupError("Restore destination contains a non-regular file")

    pre_restore_backup = None
    if destination.is_dir() and any(destination.iterdir()):
        pre_restore_backup = create_backup(destination, name="pre-restore")

    rollback_root = STATE_DIR / "restore-rollback"
    rollback_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(rollback_root, 0o700)
    rollback = Path(tempfile.mkdtemp(prefix="apply-", dir=rollback_root))
    changed: list[tuple[Path, Path | None]] = []
    try:
        for source, relative in staged_files:
            target = destination.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            current = destination
            for part in relative.parts[:-1]:
                current = current / part
                if current.is_symlink():
                    raise BackupError("Restore destination contains a symlink")
            previous: Path | None = None
            if target.exists():
                if target.is_symlink() or not target.is_file():
                    raise BackupError("Restore destination contains a non-regular file")
                previous = rollback.joinpath(*relative.parts)
                previous.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                shutil.copy2(target, previous, follow_symlinks=False)
            changed.append((target, previous))
            fd, temporary = tempfile.mkstemp(prefix=".yujruu-restore-", suffix=".tmp", dir=target.parent)
            try:
                with os.fdopen(fd, "wb") as output, source.open("rb") as input_stream:
                    shutil.copyfileobj(input_stream, output, length=1024 * 1024)
                    output.flush()
                    os.fsync(output.fileno())
                os.chmod(temporary, 0o600)
                os.replace(temporary, target)
            finally:
                Path(temporary).unlink(missing_ok=True)
    except Exception as error:
        rollback_errors: list[str] = []
        for target, previous in reversed(changed):
            try:
                if previous is None:
                    target.unlink(missing_ok=True)
                else:
                    fd, temporary = tempfile.mkstemp(prefix=".yujruu-rollback-", suffix=".tmp", dir=target.parent)
                    try:
                        with os.fdopen(fd, "wb") as output, previous.open("rb") as input_stream:
                            shutil.copyfileobj(input_stream, output, length=1024 * 1024)
                            output.flush()
                            os.fsync(output.fileno())
                        shutil.copystat(previous, temporary, follow_symlinks=False)
                        os.replace(temporary, target)
                    finally:
                        Path(temporary).unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        if rollback_errors:
            raise BackupError(f"Restore failed and rollback needs attention: {error}; {rollback_errors}") from error
        raise BackupError(f"Restore failed; changed files were rolled back: {error}") from error
    finally:
        shutil.rmtree(rollback, ignore_errors=True)

    return {
        "status": "restored",
        "restoredFiles": len(changed),
        "preRestoreBackup": pre_restore_backup,
        "destination": str(destination),
    }
