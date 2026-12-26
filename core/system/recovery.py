#!/usr/bin/env python3
"""Reviewed, user-scoped configuration restore workflow and CLI."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path, PurePosixPath
from typing import Any

from core.system import config_backups as engine


class RecoveryError(RuntimeError):
    """A restore review or apply operation failed safely."""


def _manifest_for(archive: Path) -> dict[str, Any]:
    manifest_path = archive.with_suffix(archive.suffix + ".json")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise RecoveryError("Backup manifest is missing or unreadable") from error
    if (
        not isinstance(manifest, dict)
        or type(manifest.get("schemaVersion")) is not int
        or manifest.get("schemaVersion") != 1
        or manifest.get("archive") != archive.name
        or not isinstance(manifest.get("files"), list)
    ):
        raise RecoveryError("Backup manifest is invalid or does not match the archive")
    source = manifest.get("source")
    if not isinstance(source, str) or not source.startswith("~/"):
        raise RecoveryError("Backup source path is missing or unsafe")
    relative_source = PurePosixPath(source[2:])
    if relative_source.is_absolute() or any(part in {"", ".", ".."} for part in relative_source.parts):
        raise RecoveryError("Backup source path contains unsafe components")
    return manifest


def stage_backup(archive_path: str | Path) -> dict[str, Any]:
    archive = Path(archive_path).expanduser().resolve(strict=True)
    if archive.parent != engine.BACKUP_DIR.resolve():
        raise RecoveryError("Restore archive must be inside the managed backup directory")
    manifest = _manifest_for(archive)
    staged = engine.stage_restore(archive)
    expected = {
        item.get("path"): item
        for item in manifest["files"]
        if isinstance(item, dict) and isinstance(item.get("path"), str)
    }
    actual = {item["path"]: item for item in staged["files"]}
    if len(expected) != len(manifest["files"]) or set(expected) != set(actual):
        shutil.rmtree(staged["stagingDirectory"], ignore_errors=True)
        raise RecoveryError("Archive contents do not match the backup manifest")

    for relative, item in actual.items():
        source = expected[relative]
        if (
            source.get("size") != item.get("size")
            or source.get("sha256") != item.get("sha256")
        ):
            shutil.rmtree(staged["stagingDirectory"], ignore_errors=True)
            raise RecoveryError(f"Backup integrity check failed for {relative}")

    suggested = engine.HOME.joinpath(*PurePosixPath(manifest["source"][2:]).parts)
    return {**staged, "suggestedDestination": str(suggested), "backupName": manifest.get("name", archive.stem)}


def _safe_destination(raw: str | Path) -> Path:
    destination = Path(raw).expanduser()
    if not destination.is_absolute():
        destination = engine.HOME / destination
    try:
        relative = destination.relative_to(engine.HOME)
    except ValueError as error:
        raise RecoveryError("Restore destination must be inside the current user's home") from error
    if any(part in {"", ".", ".."} for part in relative.parts):
        raise RecoveryError("Restore destination contains unsafe path components")
    if not relative.parts:
        raise RecoveryError("Restoring over the entire home directory is not allowed")

    current = engine.HOME
    for part in relative.parts[:-1]:
        current = current / part
        if current.is_symlink():
            raise RecoveryError("Restore destination contains a symlink")
        if not current.exists():
            raise RecoveryError("Restore destination parent directory must already exist")
        if not current.is_dir():
            raise RecoveryError("Restore destination parent is not a directory")
    if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
        raise RecoveryError("Restore destination must be a regular directory")
    return destination


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_conflicts(staging_directory: str | Path, destination_directory: str | Path) -> dict[str, Any]:
    stage_root = (engine.STATE_DIR / "restore-staging").resolve()
    staging = Path(staging_directory).expanduser().resolve(strict=True)
    if stage_root not in staging.parents or not staging.is_dir():
        raise RecoveryError("Staging directory is not managed by Yujruu OS")
    destination = _safe_destination(destination_directory)

    files: list[dict[str, Any]] = []
    total_bytes = 0
    for current, dirs, filenames in os.walk(staging, followlinks=False):
        dirs[:] = sorted(name for name in dirs if not (Path(current) / name).is_symlink())
        for filename in sorted(filenames):
            source = Path(current) / filename
            if source.is_symlink() or not source.is_file():
                raise RecoveryError("Staging contains an unsupported filesystem entry")
            relative = PurePosixPath(source.relative_to(staging).as_posix())
            target = destination.joinpath(*relative.parts)
            parent = target.parent
            cursor = destination
            for part in relative.parts[:-1]:
                cursor = cursor / part
                if cursor.is_symlink():
                    raise RecoveryError(f"Restore destination contains a symlink at {cursor}")
                if cursor.exists() and not cursor.is_dir():
                    raise RecoveryError(f"Restore destination path is not a directory: {cursor}")
            if target.is_symlink() or (target.exists() and not target.is_file()):
                raise RecoveryError(f"Restore destination contains a non-regular file: {target}")
            size = source.stat().st_size
            total_bytes += size
            target_exists = target.exists()
            files.append({
                "path": relative.as_posix(),
                "status": "replace" if target_exists else "new",
                "stagedSize": size,
                "stagedSha256": _file_sha256(source),
                "existingSize": target.stat().st_size if target_exists else None,
                "existingSha256": _file_sha256(target) if target_exists else None,
            })

    replace_count = sum(item["status"] == "replace" for item in files)
    destination_relative = destination.relative_to(engine.HOME).as_posix()
    review_payload = {
        "staging": staging.name,
        "destination": destination_relative,
        "files": files,
    }
    review_token = hashlib.sha256(json.dumps(review_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16].upper()
    confirmation_phrase = f"RESTORE {staging.name} TO {destination_relative} WITH {review_token}"
    return {
        "destination": str(destination),
        "confirmationPhrase": confirmation_phrase,
        "reviewToken": review_token,
        "fileCount": len(files),
        "replaceCount": replace_count,
        "newCount": len(files) - replace_count,
        "totalBytes": total_bytes,
        "files": files,
        "requiresConfirmation": True,
    }


def apply_reviewed_restore(
    staging_directory: str | Path,
    destination_directory: str | Path,
    confirmation: str,
) -> dict[str, Any]:
    destination = _safe_destination(destination_directory)
    staging = Path(staging_directory).expanduser().resolve(strict=True)
    review = inspect_conflicts(staging, destination)
    expected = review["confirmationPhrase"]
    if confirmation != expected:
        raise RecoveryError(f"The reviewed files or destination changed. Review again and type: {expected}")
    result = engine.apply_staged_restore(staging, destination, confirmed=True)
    return {**result, "reviewedFileCount": review["fileCount"], "conflictCount": review["replaceCount"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    create = commands.add_parser("create")
    create.add_argument("source")
    create.add_argument("--name")
    stage = commands.add_parser("stage")
    stage.add_argument("archive")
    conflicts = commands.add_parser("conflicts")
    conflicts.add_argument("staging_directory")
    conflicts.add_argument("destination")
    apply = commands.add_parser("apply")
    apply.add_argument("staging_directory")
    apply.add_argument("destination")
    apply.add_argument("--confirm", required=True)
    args = parser.parse_args()

    try:
        if args.command == "list":
            result = {"backups": engine.list_backups()}
        elif args.command == "create":
            result = engine.create_backup(args.source, args.name)
        elif args.command == "stage":
            result = stage_backup(args.archive)
        elif args.command == "conflicts":
            result = inspect_conflicts(args.staging_directory, args.destination)
        else:
            result = apply_reviewed_restore(args.staging_directory, args.destination, args.confirm)
    except (engine.BackupError, RecoveryError, OSError, ValueError) as error:
        parser.exit(1, f"Recovery error: {error}\n")

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
