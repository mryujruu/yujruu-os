#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
CONFIG="$PROJECT_ROOT/apps/settings/main.qml"

if ! command -v qs >/dev/null 2>&1; then
    printf '%s\n' "Quickshell (qs) was not found in PATH." >&2
    exit 127
fi

if [[ ! -f "$CONFIG" ]]; then
    printf 'Settings QML was not found: %s\n' "$CONFIG" >&2
    exit 1
fi

# Avoid grep -q on a pipe under pipefail: grep may close the pipe early and
# make the producer fail with SIGPIPE even when the match was found.
ipc_info="$(qs ipc --path "$CONFIG" show 2>/dev/null || true)"
if grep -q "function open" <<< "$ipc_info"; then
    qs ipc --path "$CONFIG" call yujruuSettings open
else
    qs -p "$CONFIG" &
fi
