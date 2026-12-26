#!/usr/bin/env python3
"""Create and inspect private configuration backups without overwriting live files."""

from __future__ import annotations

import hashlib
import json
import os
import tarfile
import tempfile
import time
from pathlib import Path, PurePosixPath
from typing import Any

from core.paths import STATE_DIR

HOME = Path.home().resolve()
BACKUP_DIR = STATE_DIR / "backups" / "config"
ALLOWED_ROOTS = (".config/yujruu-os", ".config/hypr", ".config/quickshell")
MAX_FILES = 20_000
MAX_BYTES = 512 * 1024 * 1024


class BackupError(RuntimeError):
    """A backup operation could not be completed safely."""


def _allowed(path: Path) -> bool:
    try:
        relative = path.resolve(strict=True).relative_to(HOME).as_posix()
    except (OSError, ValueError):
        return False
    return any(relative == root or relative.startswith(root + "/") for root in ALLOWED_ROOTS)


def _digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def create_backup(paths: list[str] | None = None) -> dict[str, Any]:
    """Archive selected allowlisted config trees; symlinks and special files are skipped."""
    selected = paths or [str(HOME / root) for root in ALLOWED_ROOTS]
    files: list[Path] = []
    total = 0
    for raw in selected:
        candidate = Path(raw).expanduser()
        if not candidate.is_absolute():
            candidate = HOME / candidate
        try:
            resolved = candidate.resolve(strict=True)
            resolved.relative_to(HOME)
        except (OSError, ValueError) as error:
            raise BackupError(f"Path is missing or outside the home directory: {raw}") from error
        if not _allowed(resolved):
            raise BackupError(f"Path is outside the backup allowlist: {raw}")
        candidates = [resolved] if resolved.is_file() else sorted(resolved.rglob("*"))
        for item in candidates:
            if item.is_symlink() or not item.is_file() or not _allowed(item):
                continue
            size = item.stat().st_size
            total += size
            if len(files) >= MAX_FILES or total > MAX_BYTES:
                raise BackupError("Backup exceeds the configured file or size limit")
            files.append(item)

    BACKUP_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(BACKUP_DIR, 0o700)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime()) + f"-{time.time_ns() % 1_000_000_000:09d}"
    destination = BACKUP_DIR / f"config-{stamp}.tar.gz"
    manifest: list[dict[str, Any]] = []
    fd, temporary_name = tempfile.mkstemp(prefix=".backup-", suffix=".tar.gz", dir=BACKUP_DIR)
    os.close(fd)
    temporary = Path(temporary_name)
    try:
        with tarfile.open(temporary, "w:gz") as archive:
            for item in files:
                relative = item.relative_to(HOME).as_posix()
                archive.add(item, arcname=relative, recursive=False)
                manifest.append({"path": relative, "size": item.stat().st_size, "sha256": _digest(item)})
            payload = json.dumps({"version": 1, "created": stamp, "files": manifest}, sort_keys=True).encode()
            info = tarfile.TarInfo("manifest.json")
            info.size = len(payload)
            info.mode = 0o600
            import io
            archive.addfile(info, io.BytesIO(payload))
        os.chmod(temporary, 0o600)
        os.link(temporary, destination, follow_symlinks=False)
        temporary.unlink()
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return {"archive": str(destination), "fileCount": len(manifest), "totalBytes": total}


def inspect_backup(archive_path: str) -> dict[str, Any]:
    """Validate archive members and return the embedded manifest; never extract."""
    archive = Path(archive_path).expanduser().resolve(strict=True)
    if archive.stat().st_size > MAX_BYTES:
        raise BackupError("Backup archive is too large")
    try:
        with tarfile.open(archive, "r:gz") as bundle:
            members = bundle.getmembers()
            if len(members) > MAX_FILES + 1:
                raise BackupError("Backup contains too many entries")
            for member in members:
                name = PurePosixPath(member.name)
                if name.is_absolute() or ".." in name.parts or not (member.isfile() or member.isdir()):
                    raise BackupError("Backup contains an unsafe archive entry")
                if member.name != "manifest.json" and not any(
                    member.name == root or member.name.startswith(root + "/")
                    for root in ALLOWED_ROOTS
                ):
                    raise BackupError("Backup contains a path outside the allowlist")
            manifest_file = bundle.extractfile("manifest.json")
            if manifest_file is None:
                raise BackupError("Backup manifest is missing")
            manifest = json.loads(manifest_file.read(2 * 1024 * 1024))
            if (not isinstance(manifest, dict) or type(manifest.get("version")) is not int
                    or manifest.get("version") != 1 or not isinstance(manifest.get("files"), list)):
                raise BackupError("Unsupported or malformed backup manifest")
            return manifest
    except (OSError, UnicodeError, tarfile.TarError, json.JSONDecodeError) as error:
        raise BackupError(f"Cannot read backup: {error}") from error


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create")
    create.add_argument("paths", nargs="*")
    inspect = commands.add_parser("inspect")
    inspect.add_argument("archive")
    args = parser.parse_args()
    result = create_backup(args.paths or None) if args.command == "create" else inspect_backup(args.archive)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
