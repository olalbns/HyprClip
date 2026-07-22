from __future__ import annotations
import base64, os, shlex, sys
from pathlib import Path
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from . import cliphist, config
APP_ID="io.github.olalbns.hyprclip"

class Window(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="HyprClip")
        self.data=config.load(); config.ensure_cliphist_config(self.data); self.all_entries=[]; self.show_favorites=False
        self.set_default_size(680, 580)
        root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin_top=16, margin_bottom=16, margin_start=16, margin_end=16); self.set_child(root)
        title=Gtk.Label(label="HyprClip", xalign=0); title.add_css_class("title-1"); root.append(title)
        self.search=Gtk.SearchEntry(placeholder_text="Search clipboard history…"); self.search.connect("search-changed", lambda _w:self.render()); root.append(self.search)
        tools=Gtk.Box(spacing=8); root.append(tools)
        for label, callback in (("Refresh", self.refresh), ("Favorites", self.toggle_favorites_view), ("Clear history", self.clear), ("Install clipboard watchers", self.install_watchers)):
            b=Gtk.Button(label=label); b.connect("clicked", lambda _b, fn=callback:fn()); tools.append(b)
        self.list=Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE); scroll=Gtk.ScrolledWindow(vexpand=True); scroll.set_child(self.list); root.append(scroll)
        self.status=Gtk.Label(xalign=0, wrap=True); self.status.add_css_class("dim-label"); root.append(self.status)
        self.refresh()
    def refresh(self):
        try:
            self.all_entries=cliphist.entries(); self.render(); self.status.set_text(f"{len(self.all_entries)} history items · maximum 100 stored")
        except cliphist.ClipboardError as e: self.status.set_text(f"Error: {e}")
    def render(self):
        while (child:=self.list.get_first_child()) is not None: self.list.remove(child)
        needle=self.search.get_text().lower()
        favorites={item["id"]: item for item in self.data["favorites"]}
        if self.show_favorites:
            for favorite in self.data["favorites"]:
                if not needle or needle in favorite["preview"].lower(): self.list.append(self.favorite_row(favorite))
            if not self.data["favorites"]: self.status.set_text("No favorites saved.")
            return
        for entry in self.all_entries:
            if needle and needle not in entry.preview.lower(): continue
            self.list.append(self.row(entry, entry.identifier in favorites))
        if not self.all_entries: self.status.set_text("Clipboard history is empty. Install clipboard watchers to begin.")
    def row(self, entry, favored):
        row=Gtk.Box(spacing=8, margin_top=6, margin_bottom=6, margin_start=8, margin_end=8)
        row.append(Gtk.Image.new_from_icon_name("image-x-generic-symbolic" if entry.image else "edit-paste-symbolic"))
        text=Gtk.Label(label=entry.preview.replace("\n", " "), xalign=0, hexpand=True, ellipsize=3, max_width_chars=72); row.append(text)
        favorite=Gtk.Button(label="★" if favored else "☆", tooltip_text="Remove favorite" if favored else "Add favorite"); favorite.connect("clicked", lambda _b, e=entry:self.toggle_favorite(e)); row.append(favorite)
        delete=Gtk.Button(icon_name="user-trash-symbolic", tooltip_text="Delete"); delete.connect("clicked", lambda _b, e=entry:self.remove(e)); row.append(delete)
        copy=Gtk.Button(icon_name="edit-copy-symbolic", tooltip_text="Copy"); copy.connect("clicked", lambda _b, e=entry:self.copy(e)); row.append(copy)
        return row
    def toggle_favorites_view(self):
        self.show_favorites=not self.show_favorites; self.render()
    def favorite_row(self, favorite):
        row=Gtk.Box(spacing=8, margin_top=6, margin_bottom=6, margin_start=8, margin_end=8)
        row.append(Gtk.Image.new_from_icon_name("image-x-generic-symbolic" if favorite.get("image") else "edit-paste-symbolic"))
        row.append(Gtk.Label(label=favorite["preview"].replace("\n", " "), xalign=0, hexpand=True, ellipsize=3, max_width_chars=72))
        remove=Gtk.Button(label="★", tooltip_text="Remove favorite"); remove.connect("clicked", lambda _b, f=favorite:self.remove_favorite(f)); row.append(remove)
        copy=Gtk.Button(icon_name="edit-copy-symbolic", tooltip_text="Copy"); copy.connect("clicked", lambda _b, f=favorite:self.copy_favorite(f)); row.append(copy)
        return row
    def copy_favorite(self, favorite):
        try: cliphist.copy_bytes(base64.b64decode(favorite["data"])); self.status.set_text("Favorite copied to clipboard.")
        except cliphist.ClipboardError as e:self.status.set_text(f"Error: {e}")
    def remove_favorite(self, favorite):
        self.data["favorites"].remove(favorite); config.save(self.data); self.render()
    def copy(self, entry):
        try: cliphist.copy(entry.identifier); self.status.set_text("Copied to clipboard.")
        except cliphist.ClipboardError as e:self.status.set_text(f"Error: {e}")
    def remove(self, entry):
        try: cliphist.delete(entry.identifier); self.refresh()
        except cliphist.ClipboardError as e:self.status.set_text(f"Error: {e}")
    def clear(self):
        try: cliphist.wipe(); self.refresh()
        except cliphist.ClipboardError as e:self.status.set_text(f"Error: {e}")
    def toggle_favorite(self, entry):
        try:
            raw=cliphist.decode(entry.identifier); encoded=base64.b64encode(raw).decode()
            found=next((f for f in self.data["favorites"] if f["id"]==entry.identifier), None)
            if found: self.data["favorites"].remove(found); self.status.set_text("Favorite removed.")
            else: self.data["favorites"].append({"id":entry.identifier,"preview":entry.preview,"data":encoded,"image":entry.image}); self.status.set_text("Favorite saved.")
            config.save(self.data); self.render()
        except cliphist.ClipboardError as e:self.status.set_text(f"Error: {e}")
    def install_watchers(self):
        try:
            config.ensure_cliphist_config(self.data); unit=Path.home()/".config/systemd/user"; unit.mkdir(parents=True, exist_ok=True)
            root=Path(__file__).resolve().parent.parent; env=f"Environment=CLIPHIST_CONFIG_PATH={config.CLIPHIST_CONFIG}\n"; env+=f"Environment=PYTHONPATH={root}\n" if (root/"pyproject.toml").is_file() else ""
            for kind in ("text", "image"):
                (unit/f"hyprclip-watch-{kind}.service").write_text(f"[Unit]\nDescription=HyprClip {kind} watcher\n[Service]\nRestart=always\nRestartSec=1\n{env}ExecStart=/usr/bin/wl-paste --type {kind} --watch /usr/bin/cliphist store\n")
                names=[n for n in ("WAYLAND_DISPLAY","XDG_RUNTIME_DIR") if os.environ.get(n)]
                if names: cliphist.command("systemctl","--user","import-environment",*names)
                cliphist.command("systemctl","--user","daemon-reload"); cliphist.command("systemctl","--user","enable","--now",f"hyprclip-watch-{kind}.service")
            self.status.set_text("Text and image clipboard watchers installed.")
        except (cliphist.ClipboardError, OSError) as e:self.status.set_text(f"Error: {e}")
class App(Gtk.Application):
    def __init__(self):super().__init__(application_id=APP_ID)
    def do_activate(self):(self.props.active_window or Window(self)).present()
def main(): App().run(None)
if __name__=="__main__":main()
