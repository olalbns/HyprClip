from __future__ import annotations
import os, shutil, subprocess
from dataclasses import dataclass
from . import config
class ClipboardError(RuntimeError): pass
@dataclass(frozen=True)
class Entry:
    identifier: str
    preview: str
    image: bool = False

def env():
    data=config.load(); config.ensure_cliphist_config(data)
    return os.environ | {"CLIPHIST_CONFIG_PATH": str(config.CLIPHIST_CONFIG)}
def command(*args, binary=False):
    try:
        return subprocess.run(args, input=None, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, env=env()).stdout if binary else subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, env=env()).stdout
    except FileNotFoundError: raise ClipboardError(f"Command not found: {args[0]}")
    except subprocess.CalledProcessError as e: raise ClipboardError(e.stderr.decode() if isinstance(e.stderr, bytes) else e.stderr.strip())
def entries():
    raw=command("cliphist", "list")
    result=[]
    for line in raw.splitlines():
        if "\t" not in line: continue
        ident, preview=line.split("\t", 1)
        result.append(Entry(ident, preview, "image" in preview.lower() or "binary" in preview.lower()))
    return result
def decode(identifier): return command("cliphist", "decode", identifier, binary=True)
def copy(identifier):
    data=decode(identifier)
    try: subprocess.run(["wl-copy"], input=data, check=True, env=env())
    except FileNotFoundError: raise ClipboardError("Command not found: wl-copy")
def copy_bytes(data):
    try: subprocess.run(["wl-copy"], input=data, check=True, env=env())
    except FileNotFoundError: raise ClipboardError("Command not found: wl-copy")
def delete(identifier): command("cliphist", "delete", identifier)
def wipe(): command("cliphist", "wipe")
def tools_available(): return all(shutil.which(tool) for tool in ("cliphist", "wl-copy", "wl-paste"))
