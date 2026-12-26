#!/usr/bin/env python3
"""Inspect or switch Yujruu's reversible user-session experience mode."""

from __future__ import annotations

import argparse
import json

from core.system import experience_modes


def main() -> int:
    parser = argparse.ArgumentParser(description="Yujruu experience mode control")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("status")
    subparsers.add_parser("capabilities")
    switch = subparsers.add_parser("set")
    switch.add_argument("mode", choices=("daily", "hybrid-gaming"))
    full = subparsers.add_parser("full-experience")
    full.add_argument("enabled", choices=("on", "off"))
    args = parser.parse_args()
    try:
        if args.command == "status":
            result = experience_modes.get_mode()
        elif args.command == "capabilities":
            result = experience_modes.capabilities()
        elif args.command == "set":
            result = experience_modes.set_mode(args.mode)
        else:
            result = experience_modes.set_full_experience(args.enabled == "on")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, experience_modes.ExperienceModeError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
