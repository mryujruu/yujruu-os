#!/usr/bin/env python3
"""Explicit, local-only Wayland text clipboard history (no background polling)."""
from __future__ import annotations

import hashlib
import json
import os
import re
import selectors
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from core.paths import DATA_DIR

HISTORY_FILE = DATA_DIR / "clipboard" / "history.json"
MAX_ENTRIES = 50
MAX_ENTRY_BYTES = 64 * 1024
MAX_HISTORY_BYTES = 4 * 1024 * 1024


class ClipboardError(RuntimeError):
    pass


def _read_history() -> list[dict[str, Any]]:
    try:
        if HISTORY_FILE.stat().st_size > MAX_HISTORY_BYTES:
            raise ClipboardError("Clipboard history file exceeds the safety limit")
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ClipboardError(f"Cannot read clipboard history: {error}") from error
    if not isinstance(data, list):
        raise ClipboardError("Clipboard history has an invalid format")
    if len(data) > MAX_ENTRIES:
        raise ClipboardError("Clipboard history contains too many entries")
    for item in data:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("id"), str)
            or not re.fullmatch(r"[0-9a-f]{20}", item["id"])
            or not isinstance(item.get("text"), str)
            or len(item["text"].encode("utf-8")) > MAX_ENTRY_BYTES
        ):
            raise ClipboardError("Clipboard history contains an invalid entry")
    return data


def _write_history(items: list[dict[str, Any]]) -> None:
    directory = HISTORY_FILE.parent
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(directory, 0o700)
    fd, temporary = tempfile.mkstemp(prefix=".clipboard-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(items[:MAX_ENTRIES], stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, HISTORY_FILE)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def _read_bounded_command(command: list[str], timeout: float = 5.0) -> bytes:
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as error:
        raise ClipboardError(f"Could not read clipboard: {error}") from error

    payload = bytearray()
    errors = bytearray()
    selector = selectors.DefaultSelector()
    deadline = time.monotonic() + timeout
    try:
        assert process.stdout is not None and process.stderr is not None
        os.set_blocking(process.stdout.fileno(), False)
        os.set_blocking(process.stderr.fileno(), False)
        selector.register(process.stdout, selectors.EVENT_READ, "stdout")
        selector.register(process.stderr, selectors.EVENT_READ, "stderr")
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError
            events = selector.select(remaining)
            if not events:
                raise TimeoutError
            for key, _ in events:
                chunk = os.read(key.fileobj.fileno(), 4096)
                if not chunk:
                    selector.unregister(key.fileobj)
                elif key.data == "stdout":
                    if len(payload) + len(chunk) > MAX_ENTRY_BYTES:
                        raise ClipboardError("Clipboard item exceeds the 64 KiB text limit")
                    payload.extend(chunk)
                elif len(errors) < 4096:
                    errors.extend(chunk[:4096 - len(errors)])
        remaining = max(0.01, deadline - time.monotonic())
        return_code = process.wait(timeout=remaining)
    except (TimeoutError, subprocess.TimeoutExpired) as error:
        raise ClipboardError("Clipboard read timed out") from error
    except ClipboardError:
        raise
    except OSError as error:
        raise ClipboardError(f"Could not read clipboard: {error}") from error
    finally:
        selector.close()
        if process.poll() is None:
            process.kill()
            process.wait()
        if process.stdout:
            process.stdout.close()
        if process.stderr:
            process.stderr.close()

    if return_code != 0:
        message = errors.decode("utf-8", "replace").strip()[:300]
        raise ClipboardError(message or "Clipboard read failed")
    return bytes(payload)


def capture() -> dict[str, Any]:
    if not shutil.which("wl-paste"):
        raise ClipboardError("wl-paste is unavailable; a Wayland session is required")
    payload = _read_bounded_command(["wl-paste", "--no-newline", "--type", "text/plain;charset=utf-8"])
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ClipboardError("Only UTF-8 text clipboard items are supported") from error
    if not text:
        raise ClipboardError("Clipboard is empty")
    digest = hashlib.sha256(payload).hexdigest()[:20]
    items = _read_history()
    items = [item for item in items if item.get("id") != digest]
    entry = {"id": digest, "createdAt": int(time.time()), "text": text}
    items.insert(0, entry)
    _write_history(items)
    return {"saved": True, "id": digest, "characters": len(text), "entries": min(len(items), MAX_ENTRIES)}


def list_entries() -> list[dict[str, Any]]:
    return [{
        "id": item["id"],
        "createdAt": item.get("createdAt"),
        "characters": len(item["text"]),
        "preview": item["text"].replace("\n", " ")[:120],
    } for item in _read_history()]


def copy_entry(entry_id: str) -> dict[str, Any]:
    if not isinstance(entry_id, str) or not re.fullmatch(r"[0-9a-f]{20}", entry_id):
        raise ClipboardError("Invalid clipboard entry ID")
    item = next((item for item in _read_history() if item["id"] == entry_id), None)
    if item is None:
        raise ClipboardError("Clipboard entry not found")
    if not shutil.which("wl-copy"):
        raise ClipboardError("wl-copy is unavailable; a Wayland session is required")
    try:
        result = subprocess.run(["wl-copy", "--type", "text/plain;charset=utf-8"], input=item["text"].encode("utf-8"), capture_output=True, timeout=5, check=False)
    except (subprocess.TimeoutExpired, OSError) as error:
        raise ClipboardError(f"Could not write clipboard: {error}") from error
    if result.returncode != 0:
        raise ClipboardError(result.stderr.decode("utf-8", "replace")[:300] or "Clipboard write failed")
    return {"copied": True, "id": entry_id}


def delete_entry(entry_id: str) -> dict[str, Any]:
    items = _read_history()
    remaining = [item for item in items if item["id"] != entry_id]
    if len(remaining) == len(items):
        raise ClipboardError("Clipboard entry not found")
    _write_history(remaining)
    return {"deleted": entry_id, "remaining": len(remaining)}


def clear_history(confirmed: bool = False) -> dict[str, Any]:
    if confirmed is not True:
        raise ClipboardError("Explicit confirmation is required to clear clipboard history")
    count = len(_read_history())
    _write_history([])
    return {"cleared": count}


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Explicit Yujruu text clipboard history")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("capture")
    commands.add_parser("list")
    copy = commands.add_parser("copy"); copy.add_argument("entry_id")
    delete = commands.add_parser("delete"); delete.add_argument("entry_id")
    clear = commands.add_parser("clear"); clear.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    try:
        if args.action == "capture": result = capture()
        elif args.action == "list": result = list_entries()
        elif args.action == "copy": result = copy_entry(args.entry_id)
        elif args.action == "delete": result = delete_entry(args.entry_id)
        else: result = clear_history(args.confirm)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except ClipboardError as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
