"""Small JSON documents that persist between sessions.

On desktop each document is a file next to the code. In the packaged
Windows game (PyInstaller) the game folder may be read-only, or replaced
when a new version is unzipped, so documents go to the player's own data
folder instead (%APPDATA%\\SpecialSpacePong). In the browser (pygbag) files
live in memory and vanish when the page reloads, so documents go to the
browser's localStorage, under the file's name.
"""

import json
import os
import sys
from pathlib import Path

from utils.runtime import WEB

APP_NAME = "SpecialSpacePong"


def _user_data_dir():
    """Where the packaged game keeps its documents."""
    base = os.environ.get("APPDATA") or Path.home() / ".local" / "share"
    return Path(base) / APP_NAME


def _resolve(path):
    """The real location of a document: unchanged unless running packaged."""
    if getattr(sys, "frozen", False):
        return _user_data_dir() / Path(path).name
    return Path(path)


def _local_storage():
    from platform import window   # pygbag's bridge to the browser (only exists there)
    return window.localStorage


def load(path, default):
    """Read the JSON document at path; `default` if missing or corrupt."""
    try:
        if WEB:
            text = _local_storage().getItem(path.name)
            if text is None:
                return default
            return json.loads(text)
        with open(_resolve(path), encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, TypeError):
        return default


def save(path, data):
    """Write data as a JSON document at path."""
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if WEB:
        _local_storage().setItem(path.name, text)
        return
    path = _resolve(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
