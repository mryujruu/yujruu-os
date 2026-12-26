-- Yujruu OS default Hyprland Lua configuration.
-- Hyprland 0.55+ uses Lua; the legacy hyprland.conf format is not supported.

hl.env("PYTHONPATH", "/usr/share/yujruu-os")
hl.env("XDG_CURRENT_DESKTOP", "Yujruu")
hl.env("XDG_SESSION_TYPE", "wayland")
hl.env("XCURSOR_SIZE", "24")
hl.env("HYPRCURSOR_SIZE", "24")

hl.monitor({
    output = "",
    mode = "preferred",
    position = "auto",
    scale = "auto",
})

hl.config({
    general = {
        gaps_in = 4,
        gaps_out = 8,
        border_size = 2,
        layout = "dwindle",
    },
    decoration = {
        rounding = 8,
        active_opacity = 1.0,
        inactive_opacity = 1.0,
    },
    animations = {
        enabled = true,
    },
    input = {
        kb_layout = "us",
        follow_mouse = 1,
    },
    misc = {
        disable_hyprland_logo = true,
        force_default_wallpaper = 0,
    },
})

local mainMod = "SUPER"

hl.bind(mainMod .. " + SPACE", hl.dsp.exec_cmd(
    "qs ipc -p /usr/share/yujruu-os/shell/main.qml call yujruuLauncher toggle"
))
hl.bind(mainMod .. " + Q", hl.dsp.window.close())
hl.bind(mainMod .. " + RETURN", hl.dsp.exec_cmd("foot"))
hl.bind(mainMod .. " + E", hl.dsp.exec_cmd("thunar"))
hl.bind(mainMod .. " + V", hl.dsp.window.float({ action = "toggle" }))

hl.on("hyprland.start", function()
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP XDG_SESSION_TYPE")
    hl.exec_cmd("systemctl --user enable --now yujruu-core.service")
    hl.exec_cmd("awww-daemon &")
    hl.exec_cmd("/usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1 &")
    hl.exec_cmd("qs -p /usr/share/yujruu-os/shell/main.qml &")
end)
