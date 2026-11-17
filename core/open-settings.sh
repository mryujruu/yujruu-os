#!/bin/bash

CONFIG="$HOME/Projects/yujruu-os/apps/settings/main.qml"

if qs ipc --path "$CONFIG" show 2>/dev/null | grep -q "function open"; then
    qs ipc --path "$CONFIG" call yujruuSettings open
else
    qs -p "$CONFIG" &
fi
