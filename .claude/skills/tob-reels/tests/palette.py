import json
from pathlib import Path
import numpy as np
from PIL import Image

TOKENS = Path(__file__).resolve().parents[4] / "design" / "tripleonebars" / "tokens.json"
_KEYS = ["red", "redPressed", "onyx", "steel", "graphite", "white", "bone", "chalk"]


def token_colors():
    c = json.loads(TOKENS.read_text(encoding="utf-8"))["color"]
    return [tuple(int(c[k][i:i + 2], 16) for i in (1, 3, 5)) for k in _KEYS]


def assert_tob_palette(png_path, tolerance=18, allow_alpha=True):
    im = Image.open(png_path).convert("RGBA")
    a = np.asarray(im).astype(float)
    mask = a[..., 3] > 0 if allow_alpha else np.ones(a.shape[:2], bool)
    px = a[..., :3][mask]
    if not len(px):
        return
    px = np.unique(px, axis=0)
    cols = np.array(token_colors(), float)
    best = np.full(len(px), np.inf)
    for i in range(len(cols)):
        for j in range(i, len(cols)):
            u, v = cols[i], cols[j]
            d = v - u
            dd = float(d @ d)
            t = np.zeros(len(px)) if dd == 0 else np.clip(((px - u) @ d) / dd, 0, 1)
            dist = np.linalg.norm(px - (u + t[:, None] * d), axis=1)
            best = np.minimum(best, dist)
    bad = best > tolerance
    assert not bad.any(), f"{int(bad.sum())} off-palette colours, e.g. {px[bad][0].astype(int).tolist()} (max dist {best.max():.1f})"
