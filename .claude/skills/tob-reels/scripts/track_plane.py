"""Planar tracker for pinned labels: KLT + RANSAC homography, optional keyframe re-alignment (ECC).

track(video, frame, corners, t_in, t_out, realign=True) -> {"frames":[{"i":int,"H":[9 floats],"ok":bool}]}
  `video` is the prepared plate directory (TOB_MEDIA/<name>/work/plate, preferred: it is exactly what is rendered,
  so frame indices and 1080x1920 geometry match) or a video file (frame index = decode order, own pixels).
  `frame` is the keyframe (plate frame index, 0-based, frame i = reel time i/30); `corners` are the 4 plane corners
  there in plate pixels. H maps keyframe pixels -> frame-i pixels (row-major 3x3), so content authored in
  keyframe plate coordinates (tracked.js child box) follows the plane. Frames i in [round(t_in*30), round(t_out*30)).

Per frame: pyramidal KLT on corners inside the projected region (forward-backward checked, every point carries its
keyframe coordinate so RANSAC gives keyframe->frame directly); SIFT against the keyframe when KLT lacks points
(whip pan); with realign, ECC against the keyframe patch so error cannot accumulate. ok=false when inliers < 30 or
mean reprojection error > 3 px; once lost, the track only recovers through a verified SIFT match to the keyframe,
never by re-seeding on whatever is under the old region (a hard cut stays hidden).

CLI:  track_plane.py <reel.json> [--id ID]     track one (or every) entry of reel.tracks -> work/tracks/<id>.json
"""
import argparse
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np

FPS = 30
SCALE = 0.5
MIN_INLIERS = 30
MAX_ERR = 3.0


def media_root():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
    from build import media_root as mr
    return mr()


def _read_gray(p):
    im = cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_GRAYSCALE)
    if im is None:
        raise ValueError(f"cannot read frame {p}")
    return im


def load_gray(video, lo, hi):
    """Gray full-res frames for indices lo..hi-1 (clamped to what exists) -> {i: img}."""
    video = Path(video)
    out = {}
    if video.is_dir():
        files = {int(p.stem): p for p in video.glob("*.*") if p.stem.isdigit()}
        for i in range(lo, hi):
            if i in files:
                out[i] = _read_gray(files[i])
        return out
    cap = cv2.VideoCapture(str(video))
    i = 0
    while i < hi:
        ok, f = cap.read()
        if not ok:
            break
        if i >= lo:
            out[i] = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        i += 1
    cap.release()
    return out


def proj(H, pts):
    return cv2.perspectiveTransform(np.asarray(pts, np.float64).reshape(-1, 1, 2), H).reshape(-1, 2)


def poly_mask(shape, pts):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round(pts).astype(np.int32)], 255)
    return m


class _Tracker:
    def __init__(self, grays, key, corners, realign):
        self.g, self.k, self.realign = grays, key, realign
        self.region = np.asarray(corners, np.float64) * SCALE
        self.ref = grays[key]
        self.shape = self.ref.shape
        self.ref_mask = poly_mask(self.shape, self.region)
        self.sift = cv2.SIFT_create(nfeatures=1500)
        self.ref_kp, self.ref_des = self.sift.detectAndCompute(self.ref, self.ref_mask)
        self.matcher = cv2.BFMatcher(cv2.NORM_L2)
        h, w = self.shape
        x, y, bw, bh = cv2.boundingRect(np.round(self.region).astype(np.int32))
        self.crop = (max(0, x - 16), max(0, y - 16), min(w, x + bw + 16), min(h, y + bh + 16))

    def seed(self, gray, H):
        m = poly_mask(self.shape, proj(H, self.region))
        pts = cv2.goodFeaturesToTrack(gray, 600, 0.005, 6, mask=m, blockSize=7)
        if pts is None:
            return np.zeros((0, 2), np.float32), np.zeros((0, 2), np.float64)
        pts = pts.reshape(-1, 2).astype(np.float32)
        return pts, proj(np.linalg.inv(H), pts)

    def sift_H(self, gray):
        kp, des = self.sift.detectAndCompute(gray, None)
        if des is None or self.ref_des is None or len(kp) < 8:
            return None, 0, 0.0
        good = [a for a, b in (x for x in self.matcher.knnMatch(self.ref_des, des, k=2) if len(x) == 2)
                if a.distance < 0.75 * b.distance]
        if len(good) < 12:
            return None, 0, 0.0
        src = np.float32([self.ref_kp[m.queryIdx].pt for m in good])
        dst = np.float32([kp[m.trainIdx].pt for m in good])
        H, inl = cv2.findHomography(src, dst, cv2.RANSAC, 2.0, maxIters=4000)
        if H is None:
            return None, 0, 0.0
        k = inl.ravel() == 1
        err = float(np.linalg.norm(proj(H, src[k]) - dst[k], axis=1).mean())
        return H, int(k.sum()), err

    def ecc(self, gray, H):
        h, w = self.shape
        warped = cv2.warpPerspective(gray, H, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        valid = cv2.warpPerspective(np.full_like(gray, 255), H, (w, h), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
        mask = cv2.erode(cv2.bitwise_and(self.ref_mask, valid), np.ones((5, 5), np.uint8))
        x0, y0, x1, y1 = self.crop
        if mask[y0:y1, x0:x1].sum() / 255 < 2000:
            return None, 0.0
        C = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], np.float64)
        W = np.eye(3, dtype=np.float32)
        try:
            cc, W = cv2.findTransformECC(self.ref[y0:y1, x0:x1], warped[y0:y1, x0:x1], W, cv2.MOTION_HOMOGRAPHY,
                                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5),
                                         mask[y0:y1, x0:x1], 5)
        except cv2.error:
            return None, 0.0
        return H @ np.linalg.inv(C) @ W.astype(np.float64) @ C, float(cc)

    def run_dir(self, order):
        """order[0] is the keyframe (identity). Returns {i: (H small-scale, ok)}."""
        out = {order[0]: (np.eye(3), True)}
        prev = order[0]
        Hprev, lost = np.eye(3), False
        pts, refc = self.seed(self.g[prev], Hprev)
        crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01)
        for i in order[1:]:
            Hp, n_in, err, src = None, 0, 0.0, "klt"
            if not lost and len(pts) >= 8:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(self.g[prev], self.g[i], pts.reshape(-1, 1, 2), None,
                                                     winSize=(21, 21), maxLevel=4, criteria=crit)
                p0b, st2, _ = cv2.calcOpticalFlowPyrLK(self.g[i], self.g[prev], p1, None, winSize=(21, 21), maxLevel=4)
                fb = np.linalg.norm(p0b.reshape(-1, 2) - pts, axis=1)
                keep = (st.ravel() == 1) & (st2.ravel() == 1) & (fb < 1.0)
                p1, rc = p1.reshape(-1, 2)[keep], refc[keep]
                if len(p1) >= 12:
                    Hp, inl = cv2.findHomography(rc.astype(np.float32), p1, cv2.RANSAC, 1.5, maxIters=3000)
                    if Hp is not None:
                        k = inl.ravel() == 1
                        n_in = int(k.sum())
                        pts, refc = p1[k], rc[k]
                        err = float(np.linalg.norm(proj(Hp, refc) - pts, axis=1).mean())
            if Hp is None or n_in < MIN_INLIERS * SCALE:
                Hs, n_s, e_s = self.sift_H(self.g[i])
                src = "sift"
                if Hs is not None and n_s >= MIN_INLIERS * SCALE:
                    Hp, n_in, err = Hs, n_s, e_s
                else:
                    Hp, n_in, src = None, 0, "lost"
            if Hp is None:
                lost = True
                pts, refc = np.zeros((0, 2), np.float32), np.zeros((0, 2))
                out[i] = (Hprev, False)
                prev = i
                continue
            Hf = Hp
            if self.realign:
                He, cc = self.ecc(self.g[i], Hp)
                if He is not None and cc > 0.4 and np.abs(proj(He, self.region) - proj(Hp, self.region)).max() < 25 * SCALE * 2:
                    Hf = He
                    src += "+ecc"
            lost = False
            Hprev = Hf
            ok = n_in >= MIN_INLIERS * SCALE and err / SCALE <= MAX_ERR
            out[i] = (Hf, ok)
            if src.endswith("+ecc") or len(pts) < 150 or src.startswith("sift"):
                pts, refc = self.seed(self.g[i], Hf)
            prev = i
        return out


def track(video, frame, corners, t_in, t_out, realign=True):
    lo, hi = int(round(t_in * FPS)), int(round(t_out * FPS))
    if hi <= lo:
        raise ValueError("track: out must be after in")
    corners = np.asarray(corners, np.float64)
    if corners.shape != (4, 2):
        raise ValueError("track: corners must be 4 [x,y] points")
    a, b = min(lo, frame), max(hi, frame + 1)
    full = load_gray(video, a, b)
    if frame not in full:
        raise ValueError(f"track: keyframe {frame} not found in {video}")
    small = {i: cv2.resize(g, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_AREA) for i, g in full.items()}
    tr = _Tracker(small, frame, corners, realign)
    fwd = [i for i in range(frame, b) if i in small]
    bwd = [i for i in range(frame, a - 1, -1) if i in small]
    res = {}
    for order in (fwd, bwd):
        # stop at the first missing frame so a gap cannot be tracked across
        res.update(tr.run_dir(order))
    S, Si = np.diag([SCALE, SCALE, 1.0]), np.diag([1 / SCALE, 1 / SCALE, 1.0])
    frames = []
    for i in range(lo, hi):
        if i not in res:
            frames.append({"i": i, "H": np.eye(3).ravel().tolist(), "ok": False})
            continue
        H, ok = res[i]
        H = Si @ H @ S
        H = H / H[2, 2]
        frames.append({"i": i, "H": [round(float(v), 9) for v in H.ravel()], "ok": bool(ok)})
    return {"frames": frames}


def track_reel(reel_json, only=None):
    rp = Path(reel_json)
    reel = json.loads(rp.read_text(encoding="utf-8-sig"))
    name = reel.get("name", rp.parent.name)
    work = media_root() / name / "work"
    done = {}
    for t in reel.get("tracks") or []:
        if only and t["id"] != only:
            continue
        for k in ("frame", "corners"):
            if k not in t:
                raise ValueError(f"track '{t['id']}': missing '{k}'")
        r = track(work / "plate", int(t["frame"]), t["corners"], t.get("in", 0), t.get("out", reel.get("duration", 0)),
                  t.get("realign", True))
        d = work / "tracks"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{t['id']}.json").write_text(json.dumps(r), encoding="utf-8")
        done[t["id"]] = sum(f["ok"] for f in r["frames"]) / len(r["frames"])
    if only and only not in done:
        raise ValueError(f"no track '{only}' in {rp}")
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel")
    ap.add_argument("--id")
    a = ap.parse_args()
    for k, v in track_reel(a.reel, a.id).items():
        print(f"{k}: ok_ratio {v:.2f}")


if __name__ == "__main__":
    main()
