import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest
from PIL import Image

SK = Path(__file__).resolve().parents[1]
ENGINE = SK / "engine"
sys.path.insert(0, str(SK / "scripts"))
sys.path.insert(0, str(ENGINE))
from build import build  # noqa: E402
from track_plane import track, track_reel  # noqa: E402
from test_engine import make, render  # noqa: E402

CORNERS = [[300, 800], [800, 800], [800, 1300], [300, 1300]]


def texture(seed, n=3000):
    rng = np.random.RandomState(seed)
    img = np.zeros((n, n), np.float32)
    for sigma, amp in ((2, 1.0), (6, 1.0), (18, 0.8)):
        img += amp * cv2.GaussianBlur(rng.rand(n, n).astype(np.float32), (0, 0), sigma) / (0.3 / sigma ** 0.5)
    img = (img - img.min()) / (img.max() - img.min())
    return (img * 255).astype(np.uint8)


def offsets(n):
    return [(500 + 7 * i, 700 + 4 * i) for i in range(n)]


def write_frames(d, imgs):
    d.mkdir(parents=True, exist_ok=True)
    for i, g in enumerate(imgs):
        cv2.imwrite(str(d / f"{i:05d}.png"), g)


def pan(n=16, key=0):
    big = texture(1)
    return [big[y:y + 1920, x:x + 1080] for x, y in offsets(n)]


def proj(H, pts):
    return cv2.perspectiveTransform(np.float64(pts).reshape(-1, 1, 2), np.float64(H).reshape(3, 3)).reshape(-1, 2)


def test_track_known_pan(tmp_path):
    n = 16
    write_frames(tmp_path / "plate", pan(n))
    out = track(tmp_path / "plate", 0, CORNERS, 0, n / 30)
    assert len(out["frames"]) == n
    ox, oy = offsets(n)[0]
    for f in out["frames"]:
        dx, dy = offsets(n)[f["i"]]
        want = np.float64(CORNERS) - [dx - ox, dy - oy]
        got = proj(f["H"], CORNERS)
        assert np.abs(got - want).max() <= 1.0, (f["i"], got - want)
        assert f["ok"]


def test_track_mid_keyframe(tmp_path):
    n = 16
    write_frames(tmp_path / "plate", pan(n))
    out = track(tmp_path / "plate", 8, CORNERS, 0, n / 30)
    ox, oy = offsets(n)[8]
    for f in out["frames"]:
        dx, dy = offsets(n)[f["i"]]
        want = np.float64(CORNERS) - [dx - ox, dy - oy]
        assert np.abs(proj(f["H"], CORNERS) - want).max() <= 1.0, f["i"]


def test_track_hides_on_cut(tmp_path):
    a = pan(10)
    b = texture(2)
    imgs = a + [b[y:y + 1920, x:x + 1080] for x, y in offsets(10)]
    write_frames(tmp_path / "plate", imgs)
    out = track(tmp_path / "plate", 0, CORNERS, 0, 20 / 30)
    ok = {f["i"]: f["ok"] for f in out["frames"]}
    assert all(ok[i] for i in range(10))
    assert not any(ok[i] for i in range(10, 20)), ok


def test_track_reel_writes_json(tmp_path, media_root):
    write_frames(media_root / "t" / "work" / "plate", pan(10))
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps({"name": "t", "duration": 10 / 30,
                              "tracks": [{"id": "wall", "frame": 0, "corners": CORNERS, "in": 0, "out": 10 / 30}]}))
    res = track_reel(rj, "wall")
    p = media_root / "t" / "work" / "tracks" / "wall.json"
    assert p.is_file() and "wall" in res
    d = json.loads(p.read_text())
    assert len(d["frames"]) == 10 and len(d["frames"][0]["H"]) == 9


def tracked_html(tmp_path, media_root, H, camera=None, child=None, ok=True):
    d = media_root / "t" / "work" / "plate"
    d.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (1080, 1920), (0x1A, 0x1A, 0x1A)).save(d / "00000.jpg")
    tdir = media_root / "t" / "work" / "tracks"
    tdir.mkdir(parents=True, exist_ok=True)
    (tdir / "wall.json").write_text(json.dumps({"frames": [{"i": i, "H": H, "ok": ok} for i in range(60)]}))
    extra = {"plate": {}, "tracks": [{"id": "wall", "frame": 0, "corners": CORNERS}]}
    if camera:
        extra["camera"] = camera
    child = child or {"component": "banner", "props": {"text": "WALL"}}
    return make(tmp_path, duration=2.0, layers=[{"id": "T", "component": "tracked", "depth": "front", "in": 0, "out": 2,
                                                 "props": {"track": "wall", "child": child}}], **extra)


def probe(html, t, js):
    node = ("import { chromium } from 'playwright'; import path from 'node:path'; import { pathToFileURL } from 'node:url';"
            "const b = await chromium.launch({ executablePath: process.env.TOB_CHROME || 'C:\\\\Program Files\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe', args: ['--allow-file-access-from-files'] });"
            "const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });"
            "const errs = []; p.on('pageerror', e => errs.push(e.message));"
            f"await p.goto(pathToFileURL(path.resolve({json.dumps(str(html))})).href);"
            f"const r = await p.evaluate(async () => {{ seek({t}); await settle(); return ({js}); }});"
            "await b.close(); if (errs.length) { console.error(errs[0]); process.exit(1); } console.log(JSON.stringify(r));")
    f = ENGINE / "_probe.mjs"
    f.write_text(node)
    try:
        r = subprocess.run(["node", str(f)], capture_output=True, text=True, timeout=120, cwd=ENGINE)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


IDENT = [1, 0, 0, 0, 1, 0, 0, 0, 1]


def test_matrix3d(tmp_path, media_root):
    html = tracked_html(tmp_path, media_root, IDENT)
    got = probe(html, 0.5, "[TOB.matrix3d([1,0,0,0,1,0,0,0,1]), TOB.matrix3d([1,0,5,0,1,7,0.001,0,1])]")
    assert got[0] == "matrix3d(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1)"
    assert got[1] == "matrix3d(1,0,0,0.001,0,1,0,0,0,0,1,0,5,7,0,1)"


def test_tracked_inside_camera(tmp_path, media_root):
    # identity H + camera scale 1.35 about the centre: the plane's top-left lands where plate pixel (0,0) lands
    cam = [{"t": 0, "scale": 1.35, "cx": 0.5, "cy": 0.5, "move": "cut"}]
    html = tracked_html(tmp_path, media_root, IDENT, camera=cam)
    r = probe(html, 0.5, "(() => { const e = document.querySelector('[data-tracked-plane]');"
                         "const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; })()")
    s = 1.35
    assert abs(r[0] - (540 - 540 * s)) < 0.5 and abs(r[1] - (960 - 960 * s)) < 0.5
    assert abs(r[2] - 1080 * s) < 0.5


def test_tracked_hidden_when_not_ok(tmp_path, media_root):
    html = tracked_html(tmp_path, media_root, IDENT, ok=False)
    r = probe(html, 0.5, "document.querySelector('[data-tracked-wrap]').style.display")
    assert r == "none"


def test_tracked_renders_and_throws(tmp_path, media_root):
    html = tracked_html(tmp_path, media_root, IDENT)
    out = tmp_path / "s.png"
    r = render(html, out, "--still", "0.5")
    assert r.returncode == 0, r.stderr + r.stdout
    bad = tracked_html(tmp_path, media_root, IDENT, child={"component": "banner", "props": {}})
    r = render(bad, tmp_path / "b.png", "--still", "0.5")
    assert r.returncode != 0
