"""Platform-neutral paths shared by build.py and the scripts: media root, ${TOB_MEDIA} expansion, venv interpreters."""
import json
import os
from pathlib import Path

MEDIA_VARIABLE = "${TOB_MEDIA}"


def media_root(environ=None, home=None):
    """TOB_MEDIA, else ~/video-research/tob-reels (outside git and OneDrive-synced folders)."""
    environ = os.environ if environ is None else environ
    return Path(environ.get("TOB_MEDIA") or (Path(home) if home else Path.home()) / "video-research" / "tob-reels")


def expand_media(value, environ=None, home=None):
    """Expand a leading ${TOB_MEDIA} or ~ in a media path field of reel.json; any other string is returned unchanged."""
    if not isinstance(value, str):
        return value
    if value == MEDIA_VARIABLE or value.startswith((MEDIA_VARIABLE + "/", MEDIA_VARIABLE + "\\")):
        rest = value[len(MEDIA_VARIABLE):].lstrip("/\\")
        return str(media_root(environ, home) / rest) if rest else str(media_root(environ, home))
    if value == "~" or value.startswith(("~/", "~\\")):
        rest = value[1:].lstrip("/\\")
        base = Path(home) if home else Path.home()
        return str(base / rest) if rest else str(base)
    return value


def load_reel(path, environ=None):
    """Read reel.json and expand ${TOB_MEDIA} / ~ in source.video, music.file and transcript.file."""
    reel = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    for key, field in (("source", "video"), ("music", "file"), ("transcript", "file")):
        block = reel.get(key)
        if isinstance(block, dict) and isinstance(block.get(field), str):
            block[field] = expand_media(block[field], environ)
    return reel


def venv_python(venv, os_name=None):
    os_name = os.name if os_name is None else os_name
    venv = Path(venv)
    return venv / "Scripts" / "python.exe" if os_name == "nt" else venv / "bin" / "python"


def roto_python(repo, environ=None, os_name=None):
    """Interpreter for the matte tools: TOB_ROTO_PY, else the roto venv's python for this platform."""
    environ = os.environ if environ is None else environ
    return environ.get("TOB_ROTO_PY") or str(venv_python(Path(repo) / "vendor" / ".venvs" / "roto", os_name))
