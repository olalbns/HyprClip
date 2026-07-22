# HyprClip

HyprClip is a GTK4 clipboard history manager for Wayland and Hyprland, powered
by `cliphist`. It provides text/image history, search, copy, deletion, and
persisted favorites.

## Arch Linux dependencies

```bash
sudo pacman -S python python-gobject gtk4 cliphist wl-clipboard
```

## Run from source

```bash
cd hyprclip
PYTHONPATH=. python -m hyprclip.app
```

Click **Install clipboard watchers** once. HyprClip creates and enables two
systemd user services for text and image clipboard captures. It also configures
cliphist with a privacy-focused maximum of 100 stored items.

## Hyprland shortcut

```ini
bind = SUPER, V, exec, hyprclip
```
