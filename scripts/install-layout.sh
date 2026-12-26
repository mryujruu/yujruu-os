#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
DESTDIR="${DESTDIR:-}"

if [[ -z "$DESTDIR" && "${EUID:-$(id -u)}" -ne 0 ]]; then
    printf 'Install layout requires root unless DESTDIR is set for packaging.\n' >&2
    exit 1
fi

DATA_ROOT="$DESTDIR/usr/share/yujruu-os"
for tree in apps core shell wallpapers; do
    source_dir="$ROOT_DIR/$tree"
    [[ -d "$source_dir" ]] || continue
    while IFS= read -r -d '' source_file; do
        relative="${source_file#"$ROOT_DIR/"}"
        install -Dm644 "$source_file" "$DATA_ROOT/$relative"
    done < <(find "$source_dir" -type f -print0)
done

install -d "$DESTDIR/usr/share/applications"
for desktop_file in "$ROOT_DIR"/applications/*.desktop; do
    [[ -f "$desktop_file" ]] || continue
    install -Dm644 "$desktop_file" "$DESTDIR/usr/share/applications/$(basename "$desktop_file")"
done

install -Dm644 "$ROOT_DIR/systemd/user/yujruu-core.service" \
    "$DESTDIR/usr/lib/systemd/user/yujruu-core.service"

printf 'Yujruu OS application layout installed under %s\n' "$DATA_ROOT"
