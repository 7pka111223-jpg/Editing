"""qa(mp4, reel_json=None) -> dict; writes <stem>_qa.md, <stem>_contact.png, <stem>_safezone.png next to the mp4.

Numeric checks (all must pass): 1080x1920, 30 fps, duration (vs reel.duration +- 1 frame when a reel is given),
loudness -14 +- 1 LUFS, true peak <= -1 dBTP, frame 0 mean luma > 20. Sheets and the palette report (graphics-only
render of the reel, needs --reel) are for the agent to look at. CLI: qa.py <mp4> [--reel reel.json]
"""
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
REPO = SK.parents[2]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(SK / "engine"))
from roto import ff_popen  # noqa: E402
from tobenv import load_reel  # noqa: E402

W, H, FPS = 1080, 1920, 30
LUFS, LUFS_TOL, MAX_TP = -14.0, 1.0, -1.0
MIN_LUMA = 20
KEEP_OUT = {"top": 210, "bottom_from": 1500, "right": 140, "left": 60}
SHEET_MAX = 1280
PALETTE_TOL = 18


def _run(cmd, binary=False):
    p = ff_popen([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = p.communicate()
    if not binary:
        out = out.decode(errors="replace")
    return p.returncode, out, err.decode(errors="replace")


def _ff(args):
    rc, _, err = _run(["ffmpeg", "-y", "-hide_banner", "-nostats", "-v", "error", *args])
    if rc:
        raise RuntimeError(f"ffmpeg failed ({rc}): {err[-1500:]}")


def probe(mp4):
    rc, out, err = _run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height,avg_frame_rate:format=duration", "-of", "json", mp4])
    if rc:
        raise RuntimeError(f"ffprobe failed: {err}")
    j = json.loads(out)
    s = j["streams"][0]
    n, d = (int(x) for x in s["avg_frame_rate"].split("/"))
    return {"width": s["width"], "height": s["height"], "fps": n / d if d else 0.0,
            "duration": float(j["format"]["duration"])}


def loudness(mp4):
    rc, _, err = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-vn", "-af", "ebur128=peak=true",
                       "-f", "null", "-"])
    s = err[err.rfind("Summary:"):]
    i, tp = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", s), re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", s)
    f = lambda m: float(m.group(1)) if m and "inf" not in m.group(1) else None
    return f(i), f(tp)


def frame0_luma(mp4):
    import numpy as np
    rc, out, err = _run(["ffmpeg", "-v", "error", "-i", mp4, "-frames:v", "1", "-vf", "format=gray",
                         "-f", "rawvideo", "-"], binary=True)
    return float(np.frombuffer(out, np.uint8).mean()) if out else 0.0


def _grid(n):
    """cols, thumb width, thumb height maximising thumb size while the sheet stays <= SHEET_MAX."""
    best = None
    for c in range(1, n + 1):
        r = math.ceil(n / c)
        w = min(SHEET_MAX // c, int(SHEET_MAX / r * W / H))
        w -= w % 2
        if w >= 2 and (best is None or w > best[1]):
            best = (c, w, (round(w * H / W) // 2) * 2)
    return best


def contact_sheet(mp4, out, duration):
    n = max(1, math.ceil(duration * 2))
    c, w, h = _grid(n)
    r = math.ceil(n / c)
    _ff(["-i", mp4, "-vf", f"fps=2,scale={w}:{h},tile={c}x{r}:padding=0", "-frames:v", "1", out])


def safezone_sheet(mp4, out, duration):
    k = KEEP_OUT
    boxes = ",".join([
        f"drawbox=x=0:y=0:w=iw:h={k['top']}:color=red@0.35:t=fill",
        f"drawbox=x=0:y={k['bottom_from']}:w=iw:h=ih-{k['bottom_from']}:color=red@0.35:t=fill",
        f"drawbox=x=iw-{k['right']}:y=0:w={k['right']}:h=ih:color=red@0.35:t=fill",
        f"drawbox=x=0:y=0:w={k['left']}:h=ih:color=red@0.35:t=fill",
        f"drawbox=x={k['left']}:y={k['top']}:w=iw-{k['left']}-{k['right']}:h={k['bottom_from']}-{k['top']}:color=yellow:t=4",
    ])
    with tempfile.TemporaryDirectory() as td:
        for i in range(6):
            t = duration * (i + 0.5) / 6
            _ff(["-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-vf", f"{boxes},scale=360:640",
                 Path(td) / f"s{i}.png"])
        _ff(["-framerate", "1", "-start_number", "0", "-i", Path(td) / "s%d.png", "-vf", "tile=3x2:padding=0",
             "-frames:v", "1", out])


def _tokens():
    c = json.loads((REPO / "design" / "tripleonebars" / "tokens.json").read_text(encoding="utf-8"))["color"]
    keys = ["red", "redPressed", "onyx", "steel", "graphite", "white", "bone", "chalk"]
    return [tuple(int(c[k][i:i + 2], 16) for i in (1, 3, 5)) for k in keys]


def _off_palette(png):
    """(distinct visible colours, off-palette count, first example). A colour is on palette when it lies on a
    segment between two tokens (antialiasing, glow, opacity) within PALETTE_TOL."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(png).convert("RGBA")).astype(float)
    px = a[..., :3][a[..., 3] > 0]
    if not len(px):
        return 0, 0, None
    px = np.unique(px, axis=0)
    cols = np.array(_tokens(), float)
    best = np.full(len(px), np.inf)
    for i in range(len(cols)):
        for j in range(i, len(cols)):
            u, d = cols[i], cols[j] - cols[i]
            dd = float(d @ d)
            t = np.zeros(len(px)) if dd == 0 else np.clip(((px - u) @ d) / dd, 0, 1)
            best = np.minimum(best, np.linalg.norm(px - (u + t[:, None] * d), axis=1))
    bad = best > PALETTE_TOL
    return len(px), int(bad.sum()), (px[bad][0].astype(int).tolist() if bad.any() else None)


def palette_report(reel_json, duration, tmp):
    from build import build
    html = build(reel_json, Path(tmp) / "graphics", graphics_only=True)
    rows = []
    for i in range(4):
        t = duration * (i + 0.5) / 4
        png = Path(tmp) / f"g{i}.png"
        rc, out, err = _run(["node", SK / "engine" / "render.mjs", html, png, "--still", f"{t:.3f}", "--alpha"])
        if rc:
            return {"error": (err or out).strip()[-500:], "stills": rows}
        n, bad, ex = _off_palette(png)
        rows.append({"t": round(t, 2), "colours": n, "off_palette": bad, "example": ex})
    return {"stills": rows, "off_palette_total": sum(r["off_palette"] for r in rows)}


def qa(mp4, reel_json=None):
    mp4 = Path(mp4)
    stem = mp4.stem
    pr = probe(mp4)
    expected = None
    if reel_json:
        expected = load_reel(reel_json).get("duration")
    lufs, tp = loudness(mp4)
    luma = frame0_luma(mp4)
    checks = {
        "size": {"value": [pr["width"], pr["height"]], "expected": [W, H], "pass": (pr["width"], pr["height"]) == (W, H)},
        "fps": {"value": pr["fps"], "expected": FPS, "pass": abs(pr["fps"] - FPS) < 0.01},
        "duration": {"value": pr["duration"], "expected": expected,
                     "pass": True if expected is None else abs(pr["duration"] - expected) <= 1 / FPS + 1e-3},
        "loudness": {"value": lufs, "expected": f"{LUFS} +- {LUFS_TOL}",
                     "pass": lufs is not None and abs(lufs - LUFS) <= LUFS_TOL},
        "true_peak": {"value": tp, "expected": f"<= {MAX_TP}", "pass": tp is not None and tp <= MAX_TP},
        "frame0": {"value": round(luma, 1), "expected": f"> {MIN_LUMA}", "pass": luma > MIN_LUMA},
    }
    contact, zones = mp4.with_name(f"{stem}_contact.png"), mp4.with_name(f"{stem}_safezone.png")
    contact_sheet(mp4, contact, pr["duration"])
    safezone_sheet(mp4, zones, pr["duration"])
    palette = None
    if reel_json:
        with tempfile.TemporaryDirectory() as td:
            palette = palette_report(Path(reel_json), pr["duration"], td)
    ok = all(c["pass"] for c in checks.values())
    report = mp4.with_name(f"{stem}_qa.md")
    lines = [f"# QA: {mp4.name}", "", f"**{'PASS' if ok else 'FAIL'}**", "", "| check | value | expected | result |",
             "|---|---|---|---|"]
    lines += [f"| {k} | {c['value']} | {c['expected']} | {'ok' if c['pass'] else 'FAIL'} |" for k, c in checks.items()]
    lines += ["", f"- Contact sheet (2 fps): `{contact.name}`",
              f"- Safe-zone sheet (6 stills; red = keep-out, yellow = safe area): `{zones.name}`", ""]
    if palette is None:
        lines.append("Palette report: skipped (no --reel).")
    elif "error" in palette:
        lines.append(f"Palette report: render failed: {palette['error']}")
    else:
        lines += ["## Palette (graphics-only render, tolerance 18)", "", "| t | colours | off-palette | example |",
                  "|---|---|---|---|"]
        lines += [f"| {r['t']} | {r['colours']} | {r['off_palette']} | {r['example']} |" for r in palette["stills"]]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"pass": ok, "checks": checks, "report": str(report), "contact_sheet": str(contact),
            "safezone_sheet": str(zones), "palette": palette}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mp4")
    ap.add_argument("--reel")
    a = ap.parse_args()
    r = qa(a.mp4, a.reel)
    print(r["report"])
    for k, c in r["checks"].items():
        print(f"{'ok  ' if c['pass'] else 'FAIL'} {k}: {c['value']} (expected {c['expected']})")
    sys.exit(0 if r["pass"] else 1)
