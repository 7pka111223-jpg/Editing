import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

SK = Path(__file__).resolve().parents[1]
ENGINE = SK / "engine"
sys.path.insert(0, str(ENGINE))
from build import build  # noqa: E402
from palette import assert_tob_palette  # noqa: E402
from test_engine import make, render  # noqa: E402

CLAIMS = [{"text": "Training close to failure builds muscle", "author": "Schoenfeld", "year": 2017,
           "journal": "J Strength Cond Res"}]
CASES = {
    "level-ladder": {"teaser": False, "reveal_at": [0.2, 0.5, 0.8], "highlight": "LEGENDS"},
    "quiz": {"question": "IS DEEP SQUATTING SAFE?", "answer": "YES", "correct": True, "reveal_at": 1.0},
    "quiz-wrong": {"question": "IS DEEP SQUATTING SAFE?", "answer": "NO", "correct": False, "reveal_at": 1.0},
    "evidence-card": {"claim_index": 0},
    "counter": {"from": 0, "to": 100, "unit": "KG", "mono": True, "dur": 1.0},
    "counter-split": {"before_t": 0.1, "after_t": 0.4, "labels": ["BEFORE", "AFTER"]},
    "offer-cta": {"headline": "BUILD STRENGTH THAT LASTS", "keyword": "LEGENDS"},
    "name-card": {"name": "COACH KARIM", "role": "HEAD COACH"},
    "hud-timer": {"kind": "timer", "start": 0, "end": 45},
    "hud-reps": {"kind": "reps", "start": 0, "end": 12},
    "pip": {"src_t_in": 0.0, "src_t_out": 0.5, "x": 600, "y": 300, "size": 300},
    "callout-line": {"kind": "line", "points": [[200, 600], [800, 900]]},
    "callout-arrow": {"kind": "arrow", "points": [[200, 600], [800, 900]]},
    "callout-x": {"kind": "x", "points": [[540, 800]]},
    "callout-ring": {"kind": "ring", "points": [[540, 800]]},
    "title": {"text": "STOP DOING THIS"},
    "banner": {"text": "MYTH", "sub": "SQUATS WRECK KNEES"},
}


PLATE_CASES = ("pip", "pipbad", "counter-split")


def comp_of(case):
    return {"counter-split": "counter", "bad": "level-ladder", "pipbad": "pip"}.get(case, case.split("-")[0] if case.startswith(("quiz", "hud", "callout")) else case)


def plate(tmp_path, media_root, n=30):
    d = media_root / "t" / "work" / "plate"
    d.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        Image.new("RGB", (1080, 1920), (0x26, 0x26, 0x26) if i % 2 else (0x1A, 0x1A, 0x1A)).save(d / f"{i:05d}.jpg")


def build_case(tmp_path, media_root, case, depth="front", **extra):
    extra = {"plate": {}} if case in PLATE_CASES else {}
    if extra:
        plate(tmp_path, media_root)
    html = make(tmp_path, duration=3.0, claims=CLAIMS,
                layers=[{"id": "L", "component": comp_of(case), "depth": depth, "in": 0, "out": 3, "props": CASES[case]}],
                **extra)
    return html


def still(html, out, t=1.5, *args):
    r = render(html, out, "--still", str(t), *args)
    assert r.returncode == 0, r.stderr + r.stdout
    return out


@pytest.mark.parametrize("case", list(CASES))
def test_component_still(tmp_path, media_root, case):
    html = build_case(tmp_path, media_root, case)
    al = still(html, tmp_path / "a.png", 1.5, "--alpha")
    rgba = Image.open(al).convert("RGBA")
    flat = Image.new("RGBA", rgba.size, (10, 10, 10, 255))
    flat.alpha_composite(rgba)
    flat.convert("RGB").save(tmp_path / "s.png")
    im = np.asarray(flat.convert("RGB")).astype(int)
    assert (np.abs(im - 10).sum(axis=2) > 30).sum() > 500, "layer rendered nothing"
    assert_tob_palette(tmp_path / "s.png")
    a = np.asarray(rgba)[..., 3]
    if case in PLATE_CASES:  # the plate fills the frame: compare against the same reel without the layer
        (tmp_path / "base").mkdir()
        h0 = make(tmp_path / "base", duration=3.0, plate={})
        base = np.asarray(Image.open(still(h0, tmp_path / "b.png", 1.5, "--alpha")).convert("RGBA")).astype(int)
        a = (np.abs(np.asarray(rgba).astype(int) - base).max(axis=2) * 20).clip(0, 255)
    for name, zone in {"top": a[:210], "bottom": a[1500:], "right": a[:, 940:], "left": a[:, :60]}.items():
        assert (zone > 12).sum() == 0, f"{case}: opaque pixels in {name} keep-out"

def test_title_behind_exempt(tmp_path, media_root):
    html = build_case(tmp_path, media_root, "title", depth="behind")
    still(html, tmp_path / "s.png")


def dom(html, t):
    r = subprocess.run(["node", str(ENGINE / "dom.mjs"), str(html), str(t)], capture_output=True, text=True,
                       encoding="utf-8", cwd=ENGINE, timeout=120)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def test_ladder_order(tmp_path, media_root):
    html = build_case(tmp_path, media_root, "level-ladder")
    im = np.asarray(Image.open(still(html, tmp_path / "s.png")).convert("RGB")).astype(int)
    red = (np.abs(im - [0xE1, 0x06, 0x00]).sum(axis=2) < 30)
    ys = np.where(red.sum(axis=1) > 200)[0]
    assert len(ys), "no highlight bar"
    d = dom(html, 1.5)["roles"]["row"]
    assert len(d) == 3
    rows = sorted(d, key=lambda r: r["y"])
    assert rows[0]["y"] <= ys.mean() <= rows[0]["y"] + rows[0]["h"], "red bar is not on the top (LEGENDS) row"
    texts = dom(html, 1.5)["layers"]["L"]
    assert texts.index("LEGENDS") < texts.index("SPARTANS") < texts.index("WARRIORS")


def test_ladder_rejects_bad_level(tmp_path, media_root):
    CASES["bad"] = {"teaser": False, "reveal_at": [0, 0, 0], "highlight": "Legend"}
    html = build_case(tmp_path, media_root, "bad")
    r = render(html, tmp_path / "s.png", "--still", "1.0")
    assert r.returncode != 0 and "WARRIORS" in (r.stderr + r.stdout)


def test_cta_handle(tmp_path, media_root):
    html = build_case(tmp_path, media_root, "offer-cta")
    text = dom(html, 1.5)["layers"]["L"]
    assert "@tripleonebars" in text and 'DM "LEGENDS"' in text


def test_evidence_requires_claim(tmp_path, media_root):
    plate(tmp_path, media_root)
    html = make(tmp_path, duration=3.0, claims=[{"text": "x"}],
                layers=[{"id": "L", "component": "evidence-card", "depth": "front", "in": 0, "out": 3, "props": {"claim_index": 0}}])
    r = render(html, tmp_path / "s.png", "--still", "1.0")
    assert r.returncode != 0 and "claim needs author, year, journal" in (r.stderr + r.stdout)
    html = make(tmp_path, duration=3.0,
                layers=[{"id": "L", "component": "evidence-card", "depth": "front", "in": 0, "out": 3, "props": {"claim_index": 2}}])
    r = render(html, tmp_path / "s.png", "--still", "1.0")
    assert r.returncode != 0 and "claim needs author, year, journal" in (r.stderr + r.stdout)


def test_evidence_prints_citation(tmp_path, media_root):
    html = build_case(tmp_path, media_root, "evidence-card")
    assert "Schoenfeld · 2017 · J Strength Cond Res".upper() in dom(html, 1.5)["layers"]["L"].upper()


def test_missing_required_prop_throws(tmp_path, media_root):
    html = make(tmp_path, duration=3.0,
                layers=[{"id": "L", "component": "name-card", "depth": "front", "in": 0, "out": 3, "props": {"name": "X"}}])
    r = render(html, tmp_path / "s.png", "--still", "1.0")
    assert r.returncode != 0 and "role" in (r.stderr + r.stdout)


def test_pip_outside_safe_area_throws(tmp_path, media_root):
    CASES["pipbad"] = {"src_t_in": 0, "src_t_out": 1, "x": 800, "y": 300, "size": 300}
    html = build_case(tmp_path, media_root, "pipbad")
    r = render(html, tmp_path / "s.png", "--still", "1.0")
    assert r.returncode != 0 and "safe" in (r.stderr + r.stdout)


def test_quiz_expands_to_effects(tmp_path, media_root):
    def eff(case, in_=2.0):
        plate(tmp_path, media_root)
        rj = tmp_path / "reel.json"
        rj.write_text(json.dumps({"name": "t", "duration": 6, "layers": [
            {"id": "q", "component": "quiz", "depth": "front", "in": in_, "out": 5, "props": CASES[case]}]}))
        html = build(rj, tmp_path / "out")
        s = html.read_text(encoding="utf-8")
        i = s.index("window.REEL_DATA=") + len("window.REEL_DATA=")
        return json.loads(s[i:s.index(";window.TOKEN_DATA")])["effects"]
    w = eff("quiz-wrong")
    assert w == [{"type": "tint", "color": "red", "in": 3.0, "out": 5}]
    c = eff("quiz")
    assert c[0]["type"] == "outline" and c[0]["color"] == "chalk" and c[0]["in"] == 3.0 and c[0]["out"] == 5


def test_ctx_glow_token_only(tmp_path, media_root):
    html = make(tmp_path, duration=1.0)
    s = html.read_text(encoding="utf-8")
    html.write_text(s.replace("TOB.init(window.REEL_DATA", "TOB.register('g',(r,p,c)=>{c.glow(p.c);return()=>{}});TOB.init(window.REEL_DATA", 1),
                    encoding="utf-8")
    for col, ok in (("red", True), ("#E10600", True), ("#00FF00", False)):
        t = html.read_text(encoding="utf-8")
        h2 = tmp_path / f"g_{ok}.html"
        h2.write_text(t.replace('"layers": []', json.dumps({"layers": [{"id": "g", "component": "g", "in": 0, "out": 1, "props": {"c": col}}]})[1:-1]), encoding="utf-8")
        r = render(h2, tmp_path / "g.png", "--still", "0.5")
        assert (r.returncode == 0) == ok, r.stderr
