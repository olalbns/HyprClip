from __future__ import annotations
import json
from pathlib import Path
ROOT = Path.home()/".config"/"hyprclip"
CONFIG = ROOT/"config.json"
CLIPHIST_CONFIG = ROOT/"cliphist.conf"
DEFAULT = {"favorites": [], "max_items": 100}
def load():
    try: return DEFAULT | json.loads(CONFIG.read_text())
    except (OSError, json.JSONDecodeError): return DEFAULT.copy()
def save(data):
    ROOT.mkdir(parents=True, exist_ok=True); CONFIG.write_text(json.dumps(data, indent=2)+"\n")
def ensure_cliphist_config(data):
    ROOT.mkdir(parents=True, exist_ok=True)
    CLIPHIST_CONFIG.write_text(f"max-items {int(data.get('max_items', 100))}\nmax-dedupe-search 100\n")
