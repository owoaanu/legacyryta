import os
import sys
from pathlib import Path

def get_user_data_dir() -> Path:
    """Returns OS-compliant user application data directory.
    - Linux: ~/.local/share/legacyryta (or $XDG_DATA_HOME)
    - macOS: ~/Library/Application Support/LegacyRyta
    - Windows: %APPDATA%/LegacyRyta
    """
    home = Path.home()
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        base = Path(appdata) if appdata else home / "AppData" / "Roaming"
        data_dir = base / "LegacyRyta"
    elif sys.platform == "darwin":
        data_dir = home / "Library" / "Application Support" / "LegacyRyta"
    else: # Linux / Unix
        xdg = os.environ.get("XDG_DATA_HOME")
        base = Path(xdg) if xdg else home / ".local" / "share"
        data_dir = base / "legacyryta"

    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir

def get_fonts_dir() -> str:
    """Returns persistent directory for custom user fonts."""
    fonts_dir = get_user_data_dir() / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)
    return str(fonts_dir)

def get_presets_path() -> str:
    """Returns persistent filepath for user custom presets."""
    return str(get_user_data_dir() / "presets.json")

def get_autosave_path() -> str:
    """Returns persistent filepath for project autosave state."""
    return str(get_user_data_dir() / "autosave.json")

