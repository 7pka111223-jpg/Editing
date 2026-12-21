"""Anatomy figure: SVG assets, muscles.json coverage, rendering, figure-mode expansion, validator check."""
import copy
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "engine"))
sys.path.insert(0, str(SK / "scripts"))
from palette import assert_tob_palette  # noqa: E402
from test_engine import make, render  # noqa: E402
from validate import validate  # noqa: E402
from test_validate import GOOD  # noqa: E402

AN = SK / "assets" / "anatomy"
MUSCLES = json.loads((SK / "assets" / "muscles.json").read_text(encoding="utf-8"))


def path_d(view, mid):
    m = re.search(rf'<path id="m-{mid}" d="([^"]+)"', (AN / f"{view}.svg").read_text(encoding="utf-8"))
    return m.group(1) if m else None


def bbox(view, mid):
    n = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", path_d(view, mid))]
    xs, ys = n[0::2], n[1::2]
    return min(xs), min(ys), max(xs), max(ys)


def test_every_muscle_has_path():
    assert len(MUSCLES) >= 18
    for m in MUSCLES:
        assert m["id"] and m["en"] and m["ar"] and m["views"], m
        assert any(path_d(v, m["id"]) for v in m["views"]), f"{m['id']} has no m-{m['id']} path in {m['views']}"


def test_notice_names_upstream():
    t = (AN / "NOTICE.md").read_text(encoding="utf-8")
    assert "react-body-highlighter" in t and "MIT" in t and "GV79" in t


def fig(tmp_path, props, t=1.5, **extra):
    layers = [{"id": "F", "component": "anatomy", "depth": "front", "in": 0, "out": 3, "props": props}]
    html = make(tmp_path, duration=3.0, layers=layers, **extra)
    out = tmp_path / "s.png"
    r = render(html, out, "--still", str(t))
    assert r.returncode == 0, r.stderr + r.stdout
    return out


def red_mask(png):
    im = np.asarray(Image.open(png).convert("RGB")).astype(int)
    return np.abs(im - [0xE1, 0x06, 0x00]).sum(axis=2) < 40


# default placement for side "left": svg box x 60, y 300, 400 x 800 (scale 0.4)
def box(view, mid, x0=60, y0=300, s=0.4):
    a, b, c, d = bbox(view, mid)
    return int(x0 + a * s), int(y0 + b * s), int(x0 + c * s), int(y0 + d * s)


def count(mask, b):
    return int(mask[b[1]:b[3], b[0]:b[2]].sum())


def test_lats_lit_not_chest(tmp_path, media_root):
    back = red_mask(fig(tmp_path, {"muscle": "lats", "view": "back", "label_lang": "en"}))
    assert count(back, box("back", "lats")) > 400
    front_dir = tmp_path / "f"
    front_dir.mkdir()
    front = red_mask(fig(front_dir, {"muscle": "lats", "view": "front", "label_lang": "en"}))
    assert count(front, box("front", "chest")) == 0, "lats must not light the chest"


def test_chest_lit_not_lats_box(tmp_path, media_root):
    m = red_mask(fig(tmp_path, {"muscle": "chest", "view": "front", "label_lang": "en"}))
    assert count(m, box("front", "chest")) > 300
    assert count(m, box("front", "quads")) == 0


TOL = 18


def test_palette_and_assist(tmp_path, media_root):
    out = fig(tmp_path, {"muscle": "lats", "assist": ["rear-delts", "biceps"], "view": "back", "label_lang": "both"})
    # Inside the glow halo, antialiased chalk outlines blend three token colours (red glow over chalk over graphite),
    # which no two-colour token line covers (measured max distance 57.6). Mask the halo (lats box + 40 px) and
    # hold everything else - body, assist, label card - to the default palette tolerance.
    im = Image.open(out).convert('RGB')
    x0, y0, x1, y1 = box('back', 'lats')
    im.paste((10, 10, 10), (x0 - 40, y0 - 40, x1 + 40, y1 + 40))
    im.save(tmp_path / 'masked.png')
    assert_tob_palette(tmp_path / 'masked.png', tolerance=TOL)


def test_assist_is_chalk_at_035(tmp_path, media_root):
    out = fig(tmp_path, {"muscle": "lats", "assist": ["rear-delts"], "view": "back", "label_lang": "en"})
    px = np.asarray(Image.open(out).convert("RGB")).astype(int)[476, 159]
    assert np.abs(px - round(0.35 * 244 + 0.65 * 38)).max() <= 8, px.tolist()


def test_side_delts_front(tmp_path, media_root):
    m = red_mask(fig(tmp_path, {"muscle": "side-delts", "view": "front", "label_lang": "ar"}))
    assert count(m, box("front", "side-delts")) > 150


def test_turn_arriving_view(tmp_path, media_root):
    p = {"muscle": "lats", "view": "front", "turn_at": 1.0, "label_lang": "en"}
    m = red_mask(fig(tmp_path, p, t=1.35))
    assert count(m, box("back", "lats")) > 400, "back view with lats lit must be showing 0.35 s after turn_at"
    (tmp_path / "x").mkdir()
    assert count(red_mask(fig(tmp_path / "x", p, t=1.0)), box("back", "lats")) == 0  # squeeze midpoint: flat


def test_turn_at(tmp_path, media_root):
    p = {"muscle": "lats", "view": "front", "turn_at": 1.0, "label_lang": "en"}
    before = count(red_mask(fig(tmp_path, p, t=0.6)), box("back", "lats"))
    (tmp_path / "b").mkdir()
    after = red_mask(fig(tmp_path / "b", p, t=2.0))
    assert before == 0 and count(after, box("back", "lats")) > 400


def test_missing_prop_fails(tmp_path, media_root):
    layers = [{"id": "F", "component": "anatomy", "depth": "front", "in": 0, "out": 3, "props": {"view": "back"}}]
    html = make(tmp_path, duration=3.0, layers=layers)
    r = render(html, tmp_path / "s.png", "--still", "1")
    assert r.returncode != 0 and "muscle" in (r.stderr + r.stdout)


def test_figure_mode_expands(tmp_path, media_root):
    ms = [{"mode": "figure", "muscle": "lats", "view": "back", "side": "left", "in": 0.5, "out": 2.5}]
    m = red_mask(fig_from_muscles(tmp_path, ms))
    assert count(m, box("back", "lats")) > 400


def fig_from_muscles(tmp_path, ms):
    html = make(tmp_path, duration=3.0, muscles=ms)
    out = tmp_path / "s.png"
    r = render(html, out, "--still", "1.5")
    assert r.returncode == 0, r.stderr + r.stdout
    return out


def test_figure_mode_right_side_in_safe_area(tmp_path, media_root):
    ms = [{"mode": "figure", "muscle": "chest", "view": "front", "side": "right", "in": 0, "out": 3}]
    m = red_mask(fig_from_muscles(tmp_path, ms))
    ys, xs = np.where(m)
    fy, fx = np.where(m[:1120])  # figure only; the label bar sits further left, still inside the safe area
    assert len(fx) > 300 and fx.min() >= 540
    assert xs.min() >= 60 and xs.max() < 940 and ys.min() > 210 and ys.max() < 1500


def test_validate_unknown_muscle():
    r = copy.deepcopy(GOOD)
    r["muscles"] = [{"mode": "figure", "muscle": "biceep", "in": 1, "out": 2}]
    assert any("biceep" in m and "lats" in m for m in validate(r))
    r["muscles"] = [{"mode": "figure", "muscle": "lats", "in": 1, "out": 2}]
    r["layers"] = [{"id": "a", "component": "anatomy", "in": 0, "out": 1, "props": {"muscle": "lats", "assist": ["nope"]}}]
    assert any("nope" in m for m in validate(r))
    r["layers"][0]["props"]["assist"] = ["biceps"]
    assert validate(r) == []
