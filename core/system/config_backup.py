#!/usr/bin/env python3
"""Safe user-scoped Yujruu configuration backup and restore.

Backups contain only regular files below the Yujruu OS XDG config directory.
Restore validates the complete archive before writing and replaces files
atomically. This module never invokes privileged commands.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
import tarfile
import tempfile
import time
from pathlib import Path, PurePosixPath
from typing import Any

from core.paths import CONFIG_DIR, STATE_DIR

BACKUP_DIR = STATE_DIR / "backups" / "config"
MANIFEST_NAME = "manifest.json"
FORMAT_VERSION = 1
MAX_FILES = 5000
MAX_TOTAL_BYTES = 256 * 1024 * 1024


class BackupError(RuntimeError):
    """Raised when a backup cannot safely be created or restored."""


def _regular_files(root: Path) -> list[Path]:
    files: list[Path] = []
    if not root.exists():
        return files
    if root.is_symlink() or not root.is_dir():
        raise BackupError("Configuration path is not a regular directory")
    for path in root.rglob("*"):
        if path.is_symlink():
            continue
        if path.is_file():
            files.append(path)
            if len(files) > MAX_FILES:
                raise BackupError("Configuration contains too many files")
    return sorted(files)


def _digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def create_backup(config_dir: Path = CONFIG_DIR, backup_dir: Path = BACKUP_DIR) -> dict[str, Any]:
    """Create a verified gzip tar backup of regular config files."""
    config_dir = Path(config_dir)
    backup_dir = Path(backup_dir)
    files = _regular_files(config_dir)
    total = sum(path.stat().st_size for path in files)
    if total > MAX_TOTAL_BYTES:
        raise BackupError("Configuration backup exceeds the size limit")

    backup_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(backup_dir, 0o700)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    target = backup_dir / f"config-{stamp}-{os.getpid()}.tar.gz"
    manifest: dict[str, Any] = {"version": FORMAT_VERSION, "createdAt": int(time.time()), "files": []}

    try:
        with tarfile.open(target, "w:gz") as archive:
            for path in files:
                relative = path.relative_to(config_dir).as_posix()
                info = path.stat(follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode):
                    continue
                manifest["files"].append({
                    "path": relative,
                    "sha256": _digest(path),
                    "size": info.st_size,
                    "mode": stat.S_IMODE(info.st_mode),
                })
                archive.add(path, arcname=f"config/{relative}", recursive=False)
            payload = json.dumps(manifest, sort_keys=True).encode("utf-8")
            import io
            member = tarfile.TarInfo(MANIFEST_NAME)
            member.size = len(payload)
            member.mode = 0o600
            archive.addfile(member, io.BytesIO(payload))
        os.chmod(target, 0o600)
        verify_backup(target)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    return {"path": str(target), "fileCount": len(manifest["files"]), "sizeBytes": target.stat().st_size}


def _safe_relative(value: Any) -> PurePosixPath:
    if not isinstance(value, str) or not value or "\\" in value:
        raise BackupError("Invalid backup path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise BackupError("Backup path escapes the configuration directory")
    return path


def _read_validated(backup_path: Path) -> tuple[dict[str, Any], dict[str, bytes]]:
    try:
        with tarfile.open(backup_path, "r:gz") as archive:
            members = archive.getmembers()
            manifests = [m for m in members if m.name == MANIFEST_NAME]
            if len(manifests) != 1 or not manifests[0].isfile():
                raise BackupError("Backup manifest is missing or invalid")
            manifest_stream = archive.extractfile(manifests[0])
            if manifest_stream is None:
                raise BackupError("Cannot read backup manifest")
            manifest = json.loads(manifest_stream.read(1024 * 1024))
            if not isinstance(manifest, dict) or manifest.get("version") != FORMAT_VERSION:
                raise BackupError("Unsupported backup format")
            entries = manifest.get("files")
            if not isinstance(entries, list) or len(entries) > MAX_FILES:
                raise BackupError("Invalid backup file list")
            data: dict[str, bytes] = {}
            total = 0
            for entry in entries:
                if not isinstance(entry, dict):
                    raise BackupError("Invalid backup entry")
                relative = _safe_relative(entry.get("path"))
                name = f"config/{relative.as_posix()}"
                matches = [m for m in members if m.name == name]
                if len(matches) != 1 or not matches[0].isfile():
                    raise BackupError("Backup member is missing or not a regular file")
                member = matches[0]
                if member.size < 0 or member.size > MAX_TOTAL_BYTES:
                    raise BackupError("Backup member exceeds size limit")
                stream = archive.extractfile(member)
                if stream is None:
                    raise BackupError("Cannot read backup member")
                payload = stream.read(MAX_TOTAL_BYTES + 1)
                if len(payload) != member.size:
                    raise BackupError("Backup member size mismatch")
                if hashlib.sha256(payload).hexdigest() != entry.get("sha256"):
                    raise BackupError("Backup checksum mismatch")
                total += len(payload)
                if total > MAX_TOTAL_BYTES:
                    raise BackupError("Backup exceeds total size limit")
                if relative.as_posix() in data:
                    raise BackupError("Duplicate backup path")
                data[relative.as_posix()] = payload
            expected = {MANIFEST_NAME} | {f"config/{p}" for p in data}
            if any(m.name not in expected for m in members):
                raise BackupError("Backup contains unexpected archive entries")
            return manifest, data
    except (OSError, tarfile.TarError, json.JSONDecodeError) as error:
        raise BackupError(f"Cannot read backup: {error}") from error


def verify_backup(backup_path: Path) -> dict[str, Any]:
    manifest, data = _read_validated(Path(backup_path))
    return {"valid": True, "fileCount": len(data), "createdAt": manifest.get("createdAt")}


def restore_backup(backup_path: Path, config_dir: Path = CONFIG_DIR) -> dict[str, Any]:
    """Validate first, then atomically restore each file under config_dir."""
    config_dir = Path(config_dir)
    if config_dir.is_symlink():
        raise BackupError("Configuration directory must not be a symlink")
    manifest, data = _read_validated(Path(backup_path))
    config_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    restored = 0
    for relative, payload in data.items():
        destination = config_dir.joinpath(*PurePosixPath(relative).parts)
        parent = destination.parent
        parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        current = config_dir
        for part in PurePosixPath(relative).parts[:-1]:
            current = current / part
            if current.is_symlink():
                raise BackupError("Restore destination contains a symlink")
        if destination.exists() and (destination.is_symlink() or not destination.is_file()):
            raise BackupError("Restore destination is not a regular file")
        entry = next(item for item in manifest["files"] if item["path"] == relative)
        fd, temporary = tempfile.mkstemp(prefix=".yujruu-restore-", dir=parent)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(temporary, int(entry.get("mode", 0o600)) & 0o777)
            os.replace(temporary, destination)
            restored += 1
        finally:
            Path(temporary).unlink(missing_ok=True)
    return {"restoredFiles": restored, "createdAt": manifest.get("createdAt")}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Yujruu configuration backup utility")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("create")
    verify = sub.add_parser("verify")
    verify.add_argument("archive", type=Path)
    restore = sub.add_parser("restore")
    restore.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "create":
            result = create_backup()
        elif args.action == "verify":
            result = verify_backup(args.archive)
        else:
            result = restore_backup(args.archive)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (BackupError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
