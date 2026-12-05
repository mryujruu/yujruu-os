
#!/usr/bin/env python3
"""Persistent custom app lists for Yujruu Launcher."""

import argparse
import json
import os
import re
import sys
import uuid
from pathlib import Path


CONFIG_DIR = Path(
    os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")
) / "yujruu" / "launcher"

DATA_FILE = CONFIG_DIR / "lists.json"


def empty_data():
    return {
        "version": 1,
        "lists": [],
        "last_mode": "cosmic",
        "last_state": {}
    }


def load_data():
    if not DATA_FILE.exists():
        return empty_data()

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Invalid data format")

        data.setdefault("version", 1)
        data.setdefault("lists", [])
        data.setdefault("last_mode", "cosmic")
        data.setdefault("last_state", {})

        if not isinstance(data["lists"], list):
            raise ValueError("Lists must be an array")

        return data

    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Could not read launcher lists: {error}", file=sys.stderr)
        return empty_data()


def save_data(data):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    temporary = DATA_FILE.with_suffix(".tmp")

    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.flush()
        os.fsync(file.fileno())

    temporary.replace(DATA_FILE)


def clean_text(value, field):
    value = str(value).strip()

    if not value:
        raise ValueError(f"{field} cannot be empty")

    if len(value) > 80:
        raise ValueError(f"{field} is too long")

    return value


def find_list(data, list_id):
    for item in data["lists"]:
        if item["id"] == list_id:
            return item

    raise ValueError(f"List not found: {list_id}")


def create_list(data, name):
    name = clean_text(name, "List name")

    if any(item["name"].casefold() == name.casefold()
           for item in data["lists"]):
        raise ValueError("A list with this name already exists")

    item = {
        "id": uuid.uuid4().hex[:12],
        "name": name,
        "apps": [],
        "created": __import__("time").time()
    }

    data["lists"].append(item)
    save_data(data)
    return item


def rename_list(data, list_id, name):
    item = find_list(data, list_id)
    name = clean_text(name, "List name")

    if any(
        other["id"] != list_id
        and other["name"].casefold() == name.casefold()
        for other in data["lists"]
    ):
        raise ValueError("Another list already uses this name")

    item["name"] = name
    save_data(data)
    return item


def delete_list(data, list_id):
    item = find_list(data, list_id)
    data["lists"].remove(item)
    save_data(data)
    return {"deleted": list_id}


def add_app(data, list_id, app_id):
    item = find_list(data, list_id)
    app_id = clean_text(app_id, "Application ID")

    if app_id not in item["apps"]:
        item["apps"].append(app_id)

    save_data(data)
    return item


def remove_app(data, list_id, app_id):
    item = find_list(data, list_id)

    if app_id in item["apps"]:
        item["apps"].remove(app_id)

    save_data(data)
    return item


def move_app(data, source_id, target_id, app_id, copy=False):
    source = find_list(data, source_id)
    target = find_list(data, target_id)

    if source_id == target_id:
        raise ValueError("Source and target lists must be different")

    if app_id not in source["apps"]:
        raise ValueError("Application is not in the source list")

    if app_id not in target["apps"]:
        target["apps"].append(app_id)

    if not copy:
        source["apps"].remove(app_id)

    save_data(data)

    return {
        "source": source,
        "target": target,
        "copied": copy
    }


def set_state(data, mode=None, state=None):
    if mode is not None:
        if mode not in ("cosmic", "focus", "constellation"):
            raise ValueError("Unknown launcher mode")

        data["last_mode"] = mode

    if state is not None:
        if not isinstance(state, dict):
            raise ValueError("State must be a JSON object")

        data["last_state"] = state

    save_data(data)

    return {
        "last_mode": data["last_mode"],
        "last_state": data["last_state"]
    }


def output(value):
    print(json.dumps(value, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(
        description="Yujruu Launcher custom lists manager"
    )

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list")

    create = sub.add_parser("create")
    create.add_argument("name")

    rename = sub.add_parser("rename")
    rename.add_argument("list_id")
    rename.add_argument("name")

    delete = sub.add_parser("delete")
    delete.add_argument("list_id")

    add = sub.add_parser("add")
    add.add_argument("list_id")
    add.add_argument("app_id")

    remove = sub.add_parser("remove")
    remove.add_argument("list_id")
    remove.add_argument("app_id")

    move = sub.add_parser("move")
    move.add_argument("source_id")
    move.add_argument("target_id")
    move.add_argument("app_id")
    move.add_argument("--copy", action="store_true")

    state = sub.add_parser("state")
    state.add_argument("--mode")
    state.add_argument("--json")

    args = parser.parse_args()
    data = load_data()

    try:
        if args.command == "list":
            output(data)

        elif args.command == "create":
            output(create_list(data, args.name))

        elif args.command == "rename":
            output(rename_list(data, args.list_id, args.name))

        elif args.command == "delete":
            output(delete_list(data, args.list_id))

        elif args.command == "add":
            output(add_app(data, args.list_id, args.app_id))

        elif args.command == "remove":
            output(remove_app(data, args.list_id, args.app_id))

        elif args.command == "move":
            output(move_app(
                data,
                args.source_id,
                args.target_id,
                args.app_id,
                args.copy
            ))

        elif args.command == "state":
            saved_state = json.loads(args.json) if args.json else None
            output(set_state(data, args.mode, saved_state))

    except (ValueError, OSError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
