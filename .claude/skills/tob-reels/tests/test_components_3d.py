import colorsys
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import assert_tob_palette  # noqa: E402
from test_engine import make, render  # noqa: E402

CASES = {
    "glass-card": {"to": 2450, "unit": "KG"},
    "badge-1": {"text": "#1"},
    "badge-level": {"text": "SPARTANS"},
}
RED_HUE = 1.6  # Triple Red #E10600


def still(tmp_path, case, t, name):
    comp = "badge" if case.startswith("badge") else case
    html = make(tmp_path, duration=3.0, layers=[{"id": "L", "component": comp, "depth": "front", "in": 0, "out": 3, "props": CASES[case]}])
    out = tmp_path / name
    r = render(html, out, "--still", str(t))
    assert r.returncode == 0, r.stderr + r.stdout
    return out


def assert_red_hue(png):
    a = np.asarray(Image.open(png).convert("RGB")).reshape(-1, 3).astype(float) / 255
    mx, mn = a.max(axis=1), a.min(axis=1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    px = np.unique(a[sat > 0.3], axis=0)
    for r, g, b in px:
        d = abs(colorsys.rgb_to_hsv(r, g, b)[0] * 360 - RED_HUE)
        assert min(d, 360 - d) <= 12, f"non-red hue pixel {(r * 255, g * 255, b * 255)}"


@pytest.mark.parametrize("case", list(CASES))
def test_3d_still(tmp_path, case):
    out = still(tmp_path, case, 2.0, "a.png")
    im = np.asarray(Image.open(out).convert("RGB")).astype(int)
    assert (np.abs(im - 10).sum(axis=2) > 30).sum() > 5000, "3D layer rendered nothing"
    assert_tob_palette(out, tolerance=40)
    assert_red_hue(out)
    ys = np.where((np.abs(im - 10).sum(axis=2) > 30).any(axis=1))[0]
    xs = np.where((np.abs(im - 10).sum(axis=2) > 30).any(axis=0))[0]
    assert ys.min() >= 210 and ys.max() <= 1500 and xs.min() >= 60 and xs.max() <= 1080 - 140, "inside keep-out zone"


def test_3d_driven_by_localt(tmp_path):
    a = np.asarray(Image.open(still(tmp_path, "glass-card", 0.0, "a.png")).convert("RGB")).astype(int)
    b = np.asarray(Image.open(still(tmp_path, "glass-card", 0.6, "b.png")).convert("RGB")).astype(int)
    assert np.abs(a - b).sum() > 1000


def test_badge_missing_text_fails(tmp_path):
    html = make(tmp_path, duration=1.0, layers=[{"id": "L", "component": "badge", "depth": "front", "in": 0, "out": 1, "props": {}}])
    assert render(html, tmp_path / "x.png", "--still", "0.5").returncode != 0
