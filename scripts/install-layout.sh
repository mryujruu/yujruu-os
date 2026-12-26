#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
DESTDIR="${DESTDIR:-}"

if [[ -z "$DESTDIR" && "${EUID:-$(id -u)}" -ne 0 ]]; then
    printf 'Install layout requires root unless DESTDIR is set for packaging.\n' >&2
    exit 1
fi

RUNTIME_DATA_ROOT="/usr/share/yujruu-os"
DATA_ROOT="$DESTDIR$RUNTIME_DATA_ROOT"
for tree in apps core shell wallpapers; do
    source_dir="$ROOT_DIR/$tree"
    [[ -d "$source_dir" ]] || continue
    while IFS= read -r -d '' source_file; do
        relative="${source_file#"$ROOT_DIR/"}"
        case "$relative" in
            core/add-*.py|core/classify-services.py|core/connect-*.py|core/filter-services.py|core/fix-services.py|core/update-service-cards.py)
                continue
                ;;
        esac
        install -Dm644 "$source_file" "$DATA_ROOT/$relative"
    done < <(find "$source_dir" -type f -print0)
done

install -Dm644 "$ROOT_DIR/packaging/hyprland/hyprland.lua" "$DESTDIR/etc/skel/.config/hypr/hyprland.lua"

install -d "$DESTDIR/usr/share/applications"
for desktop_file in "$ROOT_DIR"/applications/*.desktop; do
    [[ -f "$desktop_file" ]] || continue
    install -Dm644 "$desktop_file" "$DESTDIR/usr/share/applications/$(basename "$desktop_file")"
done

install -Dm644 "$ROOT_DIR/systemd/user/yujruu-core.service" \
    "$DESTDIR/usr/lib/systemd/user/yujruu-core.service"

install -Dm644 "$ROOT_DIR/packaging/sessions/yujruu.desktop" \
    "$DESTDIR/usr/share/wayland-sessions/yujruu.desktop"
install -Dm644 "$ROOT_DIR/packaging/sddm/10-yujruu.conf" \
    "$DESTDIR/etc/sddm.conf.d/10-yujruu.conf"
install -Dm440 "$ROOT_DIR/packaging/sudoers.d/10-yujruu-wheel" \
    "$DESTDIR/etc/sudoers.d/10-yujruu-wheel"
install -Dm755 "$ROOT_DIR/packaging/helpers/yujruu-update-helper" \
    "$DESTDIR/usr/libexec/yujruu-update-helper"

install -d "$DESTDIR/usr/bin"
declare -A entrypoints=(
    [yujruu-core-daemon]="core.daemon"
    [yujruu-corectl]="core.ipc.client"
    [yujruu-hardware-center]="core.hardware"
    [yujruu-observatory]="core.observatory"
    [yujruu-command-center]="core.command_center"
    [yujruu-clipboard]="core.clipboard"
    [yujruu-screenshot]="core.screenshot"
    [yujruu-performance]="core.performance"
    [yujruu-security-audit]="core.security_audit"
    [yujruu-dev-toolsets]="core.dev_toolsets"
    [yujruu-workspace-presets]="core.workspace_presets"
)
for command_name in "${!entrypoints[@]}"; do
    module_name="${entrypoints[$command_name]}"
    wrapper="$DESTDIR/usr/bin/$command_name"
    cat > "$wrapper" <<EOF
#!/usr/bin/env bash
export PYTHONPATH="$RUNTIME_DATA_ROOT\${PYTHONPATH:+:\$PYTHONPATH}"
exec python3 -m "$module_name" "\$@"
EOF
    chmod 0755 "$wrapper"
done

printf 'Yujruu OS application layout installed under %s\n' "$DATA_ROOT"
