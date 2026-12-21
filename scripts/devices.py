"""Torch device choice shared by roto.py and music.py (no imports, so it runs in any venv)."""
import sys


def pick_device(requested, cuda, mps):
    """auto -> cuda, then mps (Apple Silicon), then cpu. An explicit unavailable device is an error."""
    if requested == "auto":
        return "cuda" if cuda else "mps" if mps else "cpu"
    if requested == "cuda" and not cuda or requested == "mps" and not mps:
        sys.exit(f"device '{requested}' is not available on this machine (use --device auto or cpu)")
    return requested


def available(torch):
    return bool(torch.cuda.is_available()), bool(getattr(torch.backends, "mps", None) and torch.backends.mps.is_available())
