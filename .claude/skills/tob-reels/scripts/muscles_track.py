"""On-body muscle tracking: MediaPipe pose -> landmark-relative muscle polygons, with a plausibility guard.

track(video, t_in, t_out, muscle, out_dir=None) -> dict, written to <work>/muscles/<muscle>_<in>.json:
  {"frames":[{"i":int,"ok":bool,"poly":[[x,y],...],"polys":{"L":[...],"R":[...]}}],"ok_ratio":float,"reason":str|None}
`i` is the plate frame number (0-based, frame i = reel time i/30) and coordinates are plate pixels (1080x1920).

Frames come from the prepared plate (`video` = TOB_MEDIA/<name>/work/plate directory, preferred: it is exactly what
is rendered; the camera transform is applied at render time like the plate's). A video file is also accepted
(frame index = round(t*30) in that file, coordinates in its own pixels; give out_dir).

MediaPipe stays 0.85-1.0 confident on wrong skeletons (back views, inverted moves), so confidence is never used; the
guard is geometric (bone-length jumps, left/right flips, inverted torso, side/back facing). ok_ratio < 0.9 means the
build converts the beat to the anatomy figure.

CLI:  muscles_track.py <reel.json>                  track every mode:"body" beat from work/plate
      muscles_track.py --plate DIR --muscle quads --in 3.0 --out 6.5 [--out-dir DIR]
"""
import argparse
import json
import os
import shutil
import urllib.request
from pathlib import Path

import numpy as np

SK = Path(__file__).resolve().parents[1]
FPS = 30
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task"
SPIKE_MODEL = Path(r"C:\Users\p001067m\video-research\mg-spikes\tracking\pose_landmarker_full.task")
LM = {"shoulder": (11, 12), "elbow": (13, 14), "wrist": (15, 16), "hip": (23, 24), "knee": (25, 26)}  # (L, R)
L_SH, R_SH, L_HIP, R_HIP, L_KN, R_KN = 11, 12, 23, 24, 25, 26
JUMP_BONES = ((L_SH, L_HIP), (R_SH, R_HIP), (L_HIP, L_KN), (R_HIP, R_KN))
JUMP_LIMIT = 0.25
WIDE = 0.30
OK_RATIO = 0.9

_T = json.loads((SK / "assets" / "body_templates.json").read_text(encoding="utf-8"))
TEMPLATES = {k: v for k, v in _T.items() if not k.startswith("_")}


def media_root():
    return Path(os.environ.get("TOB_MEDIA") or r"C:\Users\p001067m\video-research\tob-reels")


def track_path(work, muscle, t_in):
    return Path(work) / "muscles" / f"{muscle}_{t_in:g}.json"   # build.py uses the same name


# ---------- smoothing ----------
def fill_gaps(P, max_gap=6):
    P = P.copy()
    ok = np.nonzero(~np.isnan(P[:, 0, 0]))[0]
    for a, b in zip(ok[:-1], ok[1:]):
        if 1 < b - a <= max_gap + 1:
            for t in range(a + 1, b):
                u = (t - a) / (b - a)
                P[t] = (1 - u) * P[a] + u * P[b]
    return P


def _ema(x, a):
    y = x.copy()
    for t in range(1, len(x)):
        y[t] = a * x[t] + (1 - a) * y[t - 1]
    return y


def smooth_zero_phase(P, alpha=0.5):
    """Two-pass (forward then backward) exponential smoothing: the phase lags cancel, so a step's 50 % crossing
    stays on the same frame. Runs of missing (NaN) frames split the sequence."""
    out = P.copy()
    ok = ~np.isnan(P[:, 0, 0])
    t = 0
    while t < len(P):
        if not ok[t]:
            t += 1
            continue
        e = t
        while e < len(P) and ok[e]:
            e += 1
        seg = P[t:e]
        out[t:e] = _ema(_ema(seg, alpha)[::-1], alpha)[::-1]
        t = e
    return out


# ---------- geometry ----------
def body_scale(L):
    sw = np.linalg.norm(L[L_SH] - L[R_SH])
    tl = np.linalg.norm((L[L_SH] + L[R_SH]) / 2 - (L[L_HIP] + L[R_HIP]) / 2)
    return max(sw, 0.45 * tl, 1e-6)


def _pt(L, name, side):
    return L[LM[name][0 if side == "L" else 1]]


def torso_pt(L, side, u, v):
    S = (L[L_SH] + L[R_SH]) / 2
    Hm = (L[L_HIP] + L[R_HIP]) / 2
    a_sh = _pt(L, "shoulder", side) - S
    a_hp = _pt(L, "hip", side) - Hm
    return S + v * (Hm - S) + u * ((1 - v) * a_sh + v * a_hp)


def _limb(p0, p1, t0, t1, hw, prof, n=16):
    d = p1 - p0
    nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
    left, right = [], []
    for t in np.linspace(t0, t1, n):
        s = (t - t0) / (t1 - t0)
        w = hw * np.sin(np.pi * np.clip(prof["p0"] + prof["p1"] * s, 0, 1)) ** prof["pow"] * (prof["a"] + prof["b"] * s)
        c = p0 + t * d
        left.append(c + w * nrm)
        right.append(c - w * nrm)
    return np.array(left + right[::-1])


def _ellipse(c, axis, ra, rb, n=28):
    ad = axis / (np.linalg.norm(axis) + 1e-6)
    bd = np.array([-ad[1], ad[0]])
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.array([c + ra * np.cos(a) * ad + rb * np.sin(a) * bd for a in th])


def muscle_polys(L, muscle):
    """{"L": ring, "R": ring} in the landmarks' pixel space for one 33x2 landmark array."""
    tpl = TEMPLATES[muscle]
    B = body_scale(L)
    out = {}
    for side in ("L", "R"):
        ring = []
        for r in tpl["regions"]:
            if r["kind"] == "torso":
                ring.append(np.array([torso_pt(L, side, u, v) for u, v in r["uv"]]))
            elif r["kind"] == "limb":
                p0, p1 = _pt(L, r["from"], side), _pt(L, r["to"], side)
                ring.append(_limb(p0, p1, r["t"][0], r["t"][1], r["half_width"] * B, r["profile"]))
            elif r["kind"] == "ellipse":
                p0, p1 = _pt(L, r["from"], side), _pt(L, r["to"], side)
                mid = (L[L_SH] + L[R_SH]) / 2
                c = p0 + r["c_along"] * (p1 - p0) + r["c_in"] * (mid - p0)
                ring.append(_ellipse(c, p1 - p0, r["ra"] * np.linalg.norm(p1 - p0), r["rb"] * B))
        out[side] = ring[0]   # one region per muscle per side in the shipped templates
    return out


# ---------- guard ----------
def _nose_between_ears(L, tol=0.15):
    x0, x1 = sorted((L[7][0], L[8][0]))
    m = tol * body_scale(L)
    return x0 - m <= L[0][0] <= x1 + m


def guard(P, tpl):
    """P: (n,33,2) raw (gap-filled) landmarks, NaN = no pose. Returns (ok[n] bool, reasons[n] str|None)."""
    n = len(P)
    ok = np.ones(n, bool)
    reasons = [None] * n

    def flag(t, why):
        if ok[t]:
            ok[t], reasons[t] = False, why
    have = ~np.isnan(P[:, 0, 0])
    for t in range(n):
        if not have[t]:
            flag(t, "no pose detected")
    prev = None
    for t in range(n):
        if not have[t]:
            continue
        if prev is not None:
            for a, b in JUMP_BONES:
                la, lb = np.linalg.norm(P[prev, a] - P[prev, b]), np.linalg.norm(P[t, a] - P[t, b])
                if la > 1 and abs(lb - la) / la > JUMP_LIMIT:
                    flag(t, f"bone-length jump >{int(JUMP_LIMIT * 100)}% (landmarks {a}-{b})")
                    break
        prev = t
    dx = np.where(have, P[:, L_SH, 0] - P[:, R_SH, 0], np.nan)
    if have.any():
        med = np.nanmedian(np.abs(dx))
        wide = have & (np.abs(dx) > WIDE * med)
        if wide.any():
            ref = np.sign(dx[np.argmax(wide)])
            for t in np.nonzero(wide & (np.sign(dx) != ref))[0]:
                flag(t, "left/right flip (shoulders swapped: back view or lost track)")
        for t in np.nonzero(have)[0]:
            if tpl.get("upright") and (P[t, L_SH, 1] + P[t, R_SH, 1]) / 2 > (P[t, L_HIP, 1] + P[t, R_HIP, 1]) / 2:
                flag(t, "inverted torso (shoulders below hips)")
            if abs(dx[t]) / body_scale(P[t]) > 0.6 and not _nose_between_ears(P[t]):
                flag(t, "mirrored skeleton (back view: nose outside the ears)")
            mf = tpl.get("min_facing")
            if mf is not None and dx[t] / body_scale(P[t]) < mf:
                flag(t, "side or back view for a front-facing muscle")
    return ok, reasons


def build_track(P, muscle, first_frame=0):
    """P: (n,33,2) raw landmarks in plate pixels (NaN = no pose) -> track dict (see module docstring)."""
    tpl = TEMPLATES[muscle]
    P = fill_gaps(P)
    ok, reasons = guard(P, tpl)
    S = smooth_zero_phase(P)
    frames = []
    for t in range(len(P)):
        f = {"i": first_frame + t, "ok": bool(ok[t]), "poly": [], "polys": {}}
        if ok[t]:
            rings = muscle_polys(S[t], muscle)
            f["polys"] = {k: np.round(v, 1).tolist() for k, v in rings.items()}
            f["poly"] = f["polys"]["L"]
        frames.append(f)
    ratio = float(ok.mean()) if len(ok) else 0.0
    reason = None
    if ratio < OK_RATIO:
        bad = [(t, r) for t, r in enumerate(reasons) if r]
        reason = (f"{bad[0][1]} from frame {first_frame + bad[0][0]} ({len(bad)}/{len(P)} frames failed)"
                  if bad else "no frames")
    return {"frames": frames, "ok_ratio": round(ratio, 4), "reason": reason}


# ---------- pose extraction ----------
def pose_model():
    dst = media_root() / "models" / "pose_landmarker_full.task"
    if not dst.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        if SPIKE_MODEL.is_file():
            shutil.copyfile(SPIKE_MODEL, dst)
        else:
            urllib.request.urlretrieve(MODEL_URL, dst)
    return dst


def _read_frames(src, i0, i1):
    import cv2
    src = Path(src)
    if src.is_dir():
        for i in range(i0, i1):
            p = src / f"{i:05d}.jpg"
            if not p.is_file():
                break
            yield i, cv2.imread(str(p))
        return
    cap = cv2.VideoCapture(str(src))
    cap.set(cv2.CAP_PROP_POS_FRAMES, i0)
    for i in range(i0, i1):
        ok, fr = cap.read()
        if not ok:
            break
        yield i, fr
    cap.release()


def extract(src, i0, i1):
    """-> (P (n,33,2) pixel landmarks with NaN where no pose, first frame index)."""
    import cv2
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    opts = vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(pose_model())), running_mode=vision.RunningMode.VIDEO,
        num_poses=2, min_pose_detection_confidence=0.5, min_pose_presence_confidence=0.5, min_tracking_confidence=0.5)
    rows = []
    with vision.PoseLandmarker.create_from_options(opts) as lm:
        for i, bgr in _read_frames(src, i0, i1):
            h, w = bgr.shape[:2]
            img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)))
            r = lm.detect_for_video(img, int((i - i0) * 1000 / FPS))
            best, area = None, -1
            for pl in r.pose_landmarks:
                xs, ys = [p.x for p in pl], [p.y for p in pl]
                a = (max(xs) - min(xs)) * (max(ys) - min(ys))
                if a > area:
                    best, area = pl, a
            rows.append(np.full((33, 2), np.nan) if best is None else np.array([[p.x * w, p.y * h] for p in best]))
    return (np.array(rows) if rows else np.zeros((0, 33, 2))), i0


def track(video, t_in, t_out, muscle, out_dir=None):
    if muscle not in TEMPLATES:
        raise ValueError(f"muscle '{muscle}' has no body template (only mode 'figure'): templates exist for {', '.join(TEMPLATES)}")
    video = Path(video)
    i0, i1 = round(t_in * FPS), round(t_out * FPS)
    P, first = extract(video, i0, i1)
    res = build_track(P, muscle, first)
    work = Path(out_dir) if out_dir else video.parent      # plate dir .../work/plate -> .../work
    path = track_path(work, muscle, t_in)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(res), encoding="utf-8")
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reel", nargs="?")
    ap.add_argument("--plate")
    ap.add_argument("--video")
    ap.add_argument("--muscle")
    ap.add_argument("--in", dest="t_in", type=float)
    ap.add_argument("--out", dest="t_out", type=float)
    ap.add_argument("--out-dir")
    a = ap.parse_args(argv)
    if a.reel:
        rp = Path(a.reel)
        reel = json.loads(rp.read_text(encoding="utf-8-sig"))
        work = media_root() / reel.get("name", rp.parent.name) / "work"
        jobs = [(work / "plate", m["in"], m["out"], m["muscle"], work) for m in reel.get("muscles") or []
                if m.get("mode") == "body"]
    elif (a.plate or a.video) and a.muscle and a.t_in is not None and a.t_out is not None:
        jobs = [(a.plate or a.video, a.t_in, a.t_out, a.muscle, a.out_dir)]
    else:
        ap.error("give a reel.json, or --plate/--video with --muscle --in --out")
    for src, ti, to, mu, od in jobs:
        r = track(src, ti, to, mu, od)
        print(f"{mu} {ti:g}-{to:g}s: ok_ratio {r['ok_ratio']}" + (f"  FALLBACK: {r['reason']}" if r["reason"] else ""))


if __name__ == "__main__":
    main()
