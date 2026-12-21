import json
import sys
from pathlib import Path

import numpy as np

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "scripts"))
import muscles_track as mt  # noqa: E402
from validate import validate  # noqa: E402

L_SH, R_SH, L_EL, R_EL, L_HIP, R_HIP, L_KN, R_KN = 11, 12, 13, 14, 23, 24, 25, 26


def pose(n=1, inverted=False):
    """Front-facing upright person, person's left on image right. Shape (n, 33, 2)."""
    p = np.zeros((33, 2))
    p[L_SH], p[R_SH] = (600, 500), (400, 500)
    p[L_EL], p[R_EL] = (650, 700), (350, 700)
    p[L_HIP], p[R_HIP] = (570, 900), (430, 900)
    p[L_KN], p[R_KN] = (580, 1250), (420, 1250)
    p[0], p[7], p[8] = (500, 400), (540, 410), (460, 410)
    if inverted:
        for a, b in ((L_SH, L_HIP), (R_SH, R_HIP)):
            p[[a, b]] = p[[b, a]]
    return np.repeat(p[None], n, 0)


def test_lats_polygon_anchored():
    P = pose()[0]
    polys = mt.muscle_polys(P, "lats")
    assert set(polys) == {"L", "R"}
    ring = np.array(polys["L"])
    assert ring[:, 1].min() >= 500 - 1 and ring[:, 1].max() <= 900 + 1       # between shoulder and hip
    assert ring[:, 0].min() > 500                                            # person's left = image right here
    assert (np.array(polys["R"])[:, 0].max() < 500)


def test_guard_flip():
    P = pose(40)
    P[20:, [L_SH, R_SH]] = P[20:, [R_SH, L_SH]]
    ok, reasons = mt.guard(P, mt.TEMPLATES["lats"])
    assert not ok[20:].any() and ok[:20].all()
    assert ok.mean() < 0.9 and "flip" in reasons[20]


def test_guard_bone_jump():
    P = pose(30)
    P[10, [L_KN, R_KN], 1] += 0.4 * 350         # hip-knee 40 % longer for one frame
    ok, reasons = mt.guard(P, mt.TEMPLATES["quads"])
    assert not ok[10] and "bone" in reasons[10]
    assert ok[5] and ok[20]


def test_guard_inverted():
    ok, reasons = mt.guard(pose(10, inverted=True), mt.TEMPLATES["quads"])
    assert not ok.any() and "inverted" in reasons[0]
    free = dict(mt.TEMPLATES["quads"], upright=False)
    ok2, _ = mt.guard(pose(10, inverted=True), free)
    assert ok2.all()


def test_smoothing_no_lag():
    n = 60
    x = np.zeros((n, 33, 2))
    x[30:] = 1.0
    s = mt.smooth_zero_phase(x)
    first = int(np.argmax(s[:, 0, 0] >= 0.5))
    assert first == 30
    assert abs(s[29, 0, 0] + s[30, 0, 0] - 1.0) < 1e-6   # symmetric about the step: no lag


def test_build_track_output_and_missing_pose():
    P = pose(20)
    P[3] = np.nan                       # a 1-frame dropout is interpolated
    P[8:18] = np.nan                    # a long dropout is not
    out = mt.build_track(P, "quads", first_frame=100)
    assert [f["i"] for f in out["frames"]][:2] == [100, 101]
    assert out["frames"][3]["ok"] is True
    assert out["frames"][10]["ok"] is False and out["frames"][10]["poly"] == []
    assert out["frames"][6]["ok"] is True and len(out["frames"][6]["poly"]) > 8
    assert out["ok_ratio"] < 0.9 and "no pose" in out["reason"]


def test_templates_cover_spike_muscles():
    for m in ("quads", "biceps", "front-delts", "chest", "lats"):
        assert m in mt.TEMPLATES


def test_validate_template_less_muscle_cannot_be_body():
    reel = {"name": "t", "format": "technique-breakdown", "coach": "Bebo", "fps": 30, "size": [1080, 1920],
            "duration": 5, "transcript": {"file": "x.srt", "kind": "srt"}, "layers": [],
            "muscles": [{"mode": "body", "muscle": "glutes", "in": 1, "out": 2}]}
    errs = validate(reel)
    assert any("glutes" in e and "template" in e and "figure" in e for e in errs)
    reel["muscles"][0]["mode"] = "figure"
    assert validate(reel) == []
    reel["muscles"][0].update(mode="body", muscle="quads")
    assert validate(reel) == []


# ---------- render + fallback (build.py, body-muscle.js) ----------
import subprocess  # noqa: E402
from PIL import Image  # noqa: E402
sys.path.insert(0, str(SK / "engine"))
from build import build  # noqa: E402
from test_plate import setup, still, disc_bbox  # noqa: E402


def write_track(media_root, ratio=1.0, reason=None, muscle="quads", t_in=0):
    ring = [[100, 700], [700, 700], [700, 1300], [100, 1300]]          # covers the fixture disc and background
    frames = [{"i": i, "ok": True, "poly": ring, "polys": {"L": ring, "R": ring}} for i in range(0, 91)]
    p = media_root / "t" / "work" / "muscles" / f"{muscle}_{t_in:g}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"frames": frames, "ok_ratio": ratio, "reason": reason}))


def reel_with(tmp_path, clip, media_root, **track):
    beat = {"mode": "body", "muscle": "quads", "in": 0, "out": 3}
    setup(tmp_path, clip, muscles=[beat])
    if track is not None:
        write_track(media_root, **track)
    rj = tmp_path / "reel.json"
    return build(rj, tmp_path / "out2"), rj


def test_body_muscle_draws_red_on_body_only(tmp_path, media_root, synthetic_clip):
    t = 0.5                                                              # disc centre ~ (250, 950), r 100
    plain = still(setup(tmp_path, synthetic_clip), tmp_path / "plain.png", t)
    html, rj = reel_with(tmp_path, synthetic_clip, media_root)
    lit = still(html, tmp_path / "lit.png", t)
    x0, x1, y0, y1 = disc_bbox(plain)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    assert 100 < cx < 700 and 700 < cy < 1300                            # fixture disc sits inside the test polygon
    assert lit[cy, cx, 1] < plain[cy, cx, 1] * 0.6                       # body pixel multiplied toward red
    bg = (860, 160)                                                     # inside the polygon, outside the matte
    assert np.abs(lit[bg] - plain[bg]).max() <= 6
    far = (300, 900)
    assert np.abs(lit[far] - plain[far]).max() <= 2


def test_low_ok_ratio_falls_back_to_figure(tmp_path, media_root, synthetic_clip):
    beat = {"mode": "body", "muscle": "lats", "in": 0, "out": 3}
    setup(tmp_path, synthetic_clip, muscles=[beat])
    write_track(media_root, ratio=0.5, reason="left/right flip from frame 20", muscle="lats")
    rj = tmp_path / "reel.json"
    html = build(rj, tmp_path / "out2")
    text = html.read_text(encoding="utf-8")
    assert '"_body_muscles"' not in text
    assert '"component": "anatomy"' in text or '"component":"anatomy"' in text
    fb = json.loads((media_root / "t" / "work" / "fallbacks.json").read_text(encoding="utf-8"))
    assert fb == [{"beat": 0, "muscle": "lats", "in": 0, "out": 3, "reason": "left/right flip from frame 20"}]
    assert '"view":"back"' in text.replace(" ", "")                      # lats' first view, side defaults to left
    assert '"side":"left"' in text.replace(" ", "")


def test_missing_track_falls_back(tmp_path, media_root, synthetic_clip):
    setup(tmp_path, synthetic_clip, muscles=[{"mode": "body", "muscle": "quads", "in": 0, "out": 3, "side": "right"}])
    html = build(tmp_path / "reel.json", tmp_path / "out2")
    fb = json.loads((media_root / "t" / "work" / "fallbacks.json").read_text(encoding="utf-8"))
    assert len(fb) == 1 and "no track file" in fb[0]["reason"]
    assert '"side":"right"' in html.read_text(encoding="utf-8").replace(" ", "")


def test_guard_mirrored_back_view_lats():
    """Steadily mirrored skeleton: shoulder sign never changes, torso upright, bones steady -> only the facing cues catch it."""
    P = pose(40)
    P[:, 0, 0] = 720                     # nose far outside the ears: back-facing hallucination
    ok, reasons = mt.guard(P, mt.TEMPLATES["lats"])
    assert not ok.any() and "mirrored" in reasons[0]
    out = mt.build_track(P, "lats")
    assert out["ok_ratio"] < 0.9 and out["reason"]


def test_guard_lats_back_facing_shoulders():
    P = pose(40)
    P[:, [L_SH, R_SH]] = P[:, [R_SH, L_SH]]          # steady back view with real (un-mirrored) shoulder order
    P[:, [L_HIP, R_HIP]] = P[:, [R_HIP, L_HIP]]
    out = mt.build_track(P, "lats")
    assert out["ok_ratio"] < 0.9


def test_min_facing_chest_side_view():
    P = pose(20)
    P[:, L_SH, 0], P[:, R_SH, 0] = 505, 495          # narrow shoulders: side-on
    ok, reasons = mt.guard(P, mt.TEMPLATES["chest"])
    assert not ok.any() and "side or back" in reasons[0]
    assert mt.guard(pose(20), mt.TEMPLATES["chest"])[0].all()


def test_no_template_without_numeric_min_facing():
    assert all(isinstance(t["min_facing"], (int, float)) for t in mt.TEMPLATES.values())
