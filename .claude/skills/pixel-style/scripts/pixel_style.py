#!/usr/bin/env python3
"""Render the "pixel style" edit (Vlad Sateev's Pixel Style masterclass) over a talking-head clip with ffmpeg.

ffmpeg decodes and grades the source, numpy + Pillow composite the graphics frame by frame, ffmpeg encodes and
mixes the sound effects. Everything is driven by one JSON spec (see ../examples/demo.json and
../references/ffmpeg.md). All times in the spec are SOURCE seconds, so they can be copied straight from a
word-timed transcript; "word:VIDEO" looks a word up in --words (Deepgram-shaped JSON, as transcribe.py writes).

    python3 pixel_style.py spec.json [--words talk.words.json] [--preview 1.2] [--overlay-only]

--preview T     render the single frame at source time T to <out>.T.png and stop (check it before a full render)
--overlay-only  write the graphics with alpha, no footage and no camera (ProRes 4444 .mov) for DaVinci Resolve
"""
import argparse, json, math, os, random, shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]  # scripts -> pixel-style -> skills -> .claude -> repo root
T1_FONTS = REPO / "design" / "tripleonebars" / "fonts"

# ----------------------------------------------------------------------------------------------- variants
# "faithful" = the tutorial's look. "tripleonebars" = the same structure with the TripleOneBars rules
# (no bounce, no glow, no particles, square corners, Bebas Neue display, red on one thing).
VARIANTS = {
    "faithful": dict(accent="#FF2D2D", text="#FFFFFF", font_line="Inter-Bold", font_key="Inter-Black",
                     font_sub="Inter-Medium", upper_key=True, upper_sub=False, sub_tracking=0.0, motion="overshoot", glow=True, card_radius=0.16,
                     card_feather=10, card_halo=True, card_flash=True, card_blur=16, pixels=True, guide=True,
                     guide_color=None, motion_blur=3),
    "tripleonebars": dict(accent="#E10600", text="#FFFFFF", font_line="BebasNeue", font_key="BebasNeue",
                          font_sub="Inter-Bold", upper_key=True, upper_sub=True, sub_tracking=0.06, motion="calm", glow=False, card_radius=0.0,
                          card_feather=0, card_halo=False, card_flash=False, card_blur=8, pixels=False,
                          guide=True, guide_color="#F4F4F4", motion_blur=3),
}


def font(name, size):
    """Inter-* from the system Inter install (static weights); BebasNeue from the repo's design system."""
    cands = []
    if name == "BebasNeue":
        cands = [T1_FONTS / "BebasNeue.ttf", T1_FONTS / "BebasNeue.woff2"]
    elif name.startswith("Inter"):
        cands = [Path(f"/usr/share/fonts/opentype/inter/{name}.otf"), Path(f"/usr/share/fonts/truetype/inter/{name}.ttf")]
        cands += [T1_FONTS / "Inter-Variable.ttf", T1_FONTS / "Inter-Variable.woff2"]
    else:
        cands = [Path(name)]
    for c in cands:
        if c.exists():
            f = ImageFont.truetype(str(c), size)
            if c.name.startswith("Inter-Variable."):
                try:
                    f.set_variation_by_name(name.split("-", 1)[1] if "-" in name else "Bold")
                except Exception:
                    pass
            return f
    sys.exit(f"font not found: {name} (looked in {[str(c) for c in cands]})")


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------------------------------------------ easing
def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def ease_out_cubic(p):
    p = clamp01(p)
    return 1 - (1 - p) ** 3


def ease_out_expo(p):
    p = clamp01(p)
    return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)


def ease_in_out(p):
    p = clamp01(p)
    return p * p * (3 - 2 * p)


# The tutorial's pop (01:56-04:20, 07:50-08:43): scale 0 -> bigger than final -> a little under -> final,
# "increase in size fast and then slow down". Keys as (fraction of the pop, scale). Values are chosen, not measured.
OVERSHOOT_KEYS = [(0.0, 0.0), (0.42, 1.18), (0.70, 0.96), (1.0, 1.0)]


def overshoot(p):
    p = clamp01(p)
    for (a, va), (b, vb) in zip(OVERSHOOT_KEYS, OVERSHOOT_KEYS[1:]):
        if p <= b:
            q = (p - a) / (b - a)
            q = ease_out_cubic(q) if a == 0 else ease_in_out(q)
            return va + (vb - va) * q
    return 1.0


def pop_scale(variant, p):
    return overshoot(p) if variant["motion"] == "overshoot" else 0.9 + 0.1 * ease_out_cubic(p)


# ------------------------------------------------------------------------------------------------ helpers
def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate,width,height:format=duration",
                          "-of", "json", path], check=True, capture_output=True, text=True).stdout
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = any(s["codec_type"] == "audio" for s in j["streams"])
    num, den = (v["r_frame_rate"].split("/") + ["1"])[:2] if v else ("30", "1")
    return dict(fps=float(num) / float(den), w=v and v["width"], h=v and v["height"],
                dur=float(j["format"].get("duration", 0)), audio=a)


def grade_filter(g):
    """High contrast, deep blacks, pushed saturation (00:00-00:57). eq + a curves toe; values are defaults."""
    if not g:
        return ""
    c, s, b = g.get("contrast", 1.12), g.get("saturation", 1.28), g.get("brightness", -0.02)
    crush = g.get("crush", 0.06)  # how far the shadows are pulled to black
    return (f",eq=contrast={c}:saturation={s}:brightness={b},"
            f"curves=all='0/0 {crush:.3f}/0 0.5/0.48 0.88/0.92 1/1'")


class Decoder:
    """Sequential RGB frames from ffmpeg at a fixed size and fps; random access by caching the latest."""

    def __init__(self, path, start, dur, size, fps, extra_vf="", fit="cover", image=False):
        w, h = size
        fitvf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}" if fit == "cover"
                 else f"scale={w}:{h}")
        inp = ["-loop", "1", "-t", f"{dur}", "-i", path] if image else ["-ss", f"{start}", "-t", f"{dur}", "-i", path]
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", *inp, "-an", "-vf",
                                   f"{fitvf},fps={fps},format=rgb24{extra_vf}", "-f", "rawvideo", "-"],
                                  stdout=subprocess.PIPE)
        self.n, self.size, self.idx, self.last = w * h * 3, (w, h), -1, None

    def frame(self, i):
        while self.idx < i:
            buf = self.p.stdout.read(self.n)
            if len(buf) < self.n:
                break  # past the end: hold the last frame
            self.last = np.frombuffer(buf, np.uint8).reshape(self.size[1], self.size[0], 3)
            self.idx += 1
        if self.last is None:
            self.last = np.zeros((self.size[1], self.size[0], 3), np.uint8)
        return self.last

    def close(self):
        # kill, not terminate: on SIGTERM ffmpeg tries to flush into a full pipe nobody reads and hangs.
        # Killing it before closing our end also avoids broken-pipe noise when a clip is longer than needed.
        self.p.kill()
        self.p.wait()
        self.p.stdout.close()


def bezier(pts, n=64):
    """Quadratic (3 pts) or cubic (4 pts) Bezier, or a polyline (any other count), sampled to n points."""
    pts = np.asarray(pts, float)
    if len(pts) not in (3, 4):
        return pts
    t = np.linspace(0, 1, n)[:, None]
    if len(pts) == 3:
        return (1 - t) ** 2 * pts[0] + 2 * (1 - t) * t * pts[1] + t ** 2 * pts[2]
    return ((1 - t) ** 3 * pts[0] + 3 * (1 - t) ** 2 * t * pts[1] + 3 * (1 - t) * t ** 2 * pts[2] + t ** 3 * pts[3])


def trim(poly, start, end):
    """After Effects Trim Paths: the part of the polyline between fractions start..end of its length."""
    if end <= start:
        return None
    seg = np.linalg.norm(np.diff(poly, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1]
    if L == 0:
        return None
    ts = np.linspace(start * L, end * L, max(2, int(64 * (end - start)) + 2))
    return np.stack([np.interp(ts, cum, poly[:, 0]), np.interp(ts, cum, poly[:, 1])], 1)


# The tutorial draws its pixel paths by hand around the cards, "the other two sides" too (10:47-13:07).
# These defaults frame the card band from all four sides; pass "paths" in the spec to draw your own.
DEFAULT_PIXEL_PATHS = [
    [[-0.03, 0.50], [0.10, 0.47], [0.30, 0.46]], [[-0.03, 0.86], [0.12, 0.88], [0.28, 0.83]],
    [[1.03, 0.50], [0.90, 0.47], [0.70, 0.46]], [[1.03, 0.86], [0.88, 0.88], [0.72, 0.83]],
    [[0.10, -0.02], [0.14, 0.10], [0.08, 0.22]], [[0.90, -0.02], [0.86, 0.10], [0.92, 0.22]],
    [[0.18, 1.02], [0.22, 0.95], [0.12, 0.90]], [[0.82, 1.02], [0.78, 0.95], [0.88, 0.90]],
]


# --------------------------------------------------------------------------------------------- the render
class PixelStyle:
    def __init__(self, spec, words=None, overlay_only=False):
        self.spec, self.words, self.overlay_only = spec, words or [], overlay_only
        self.v = dict(VARIANTS[spec.get("variant", "faithful")])
        self.v.update(spec.get("style", {}))
        self.src = spec["source"]
        info = probe(self.src)
        self.info = info
        self.W, self.H = spec.get("size", [1080, 1920])
        self.fps = spec.get("fps", round(info["fps"], 3) or 30)
        self.t0 = float(spec.get("start", 0))
        self.t1 = float(spec.get("end", info["dur"]))
        self.nframes = int(round((self.t1 - self.t0) * self.fps))
        self.k = self.W / 1080.0  # all pixel sizes below are given for a 1080-wide frame
        self.accent = hex_rgb(self.v["accent"])
        self.build_elements()

    # -- time lookup --------------------------------------------------------------------------------
    def T(self, v):
        """Spec time -> seconds from the segment start. Numbers are source seconds; 'word:X[#n][+d]' looks X up."""
        if isinstance(v, (int, float)):
            return float(v) - self.t0
        if isinstance(v, str) and v.startswith("word:"):
            body, off = v[5:], 0.0
            for sign in "+-":
                if sign in body[1:]:
                    i = body.rindex(sign)
                    body, off = body[:i], float(body[i:])
                    break
            name, nth = (body.split("#") + ["1"])[:2]
            hits = [w for w in self.words if w.get("word", "").strip(".,!?").lower() == name.lower()
                    and w["start"] >= self.t0]
            if len(hits) < int(nth):
                sys.exit(f"word '{name}' #{nth} not found after {self.t0}s in --words")
            return hits[int(nth) - 1]["start"] + off - self.t0
        sys.exit(f"bad time: {v!r}")

    # -- elements -------------------------------------------------------------------------------------
    def build_elements(self):
        s, v, W, H, k = self.spec, self.v, self.W, self.H, self.k
        self.text = []
        for item in s.get("text", []):
            role = item.get("role", "line")
            size = int(item.get("size", {"line": 64, "keyword": 240, "sub": 58}[role]) * k)
            fname = item.get("font", {"line": v["font_line"], "keyword": v["font_key"], "sub": v["font_sub"]}[role])
            upper = (role == "keyword" and v["upper_key"]) or (role == "sub" and v["upper_sub"]) or fname == "BebasNeue"
            txt = item["text"].upper() if upper else item["text"]
            color = hex_rgb(item.get("color", v["accent"] if role == "keyword" else v["text"]))
            f = font(fname, size)
            track = item.get("tracking", v["sub_tracking"] if role == "sub" else 0.0) * size  # em -> px
            words, sp = txt.split(" "), f.getlength(" ") + track
            widths = [f.getlength(w) + track * (len(w) - 1) for w in words]
            total = sum(widths) + sp * (len(words) - 1)
            x = item.get("x", 0.5) * W - total / 2
            asc, desc = f.getmetrics()
            imgs = []
            for w_, wd in zip(words, widths):
                pad = int(size * 0.3)
                im = Image.new("RGBA", (int(wd) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
                d_, cx = ImageDraw.Draw(im), pad
                if track:  # letter-spaced label (TripleOneBars: Inter 700 uppercase, 0.06em)
                    for ch in w_:
                        d_.text((cx, pad), ch, font=f, fill=color + (255,))
                        cx += f.getlength(ch) + track
                else:
                    d_.text((pad, pad), w_, font=f, fill=color + (255,))
                imgs.append((im, x - pad, item.get("y", 0.3) * H - (asc + desc) / 2 - pad))
                x += wd + sp
            el = dict(role=role, t=self.T(item["t"]), out=self.T(item["out"]) if "out" in item else None,
                      words=imgs, size=size, glow=None)
            if role == "keyword" and v["glow"]:
                el["glow"] = self.make_glow(imgs)
            self.text.append(el)

        self.cards = []
        for i, c in enumerate(s.get("cards", [])):
            cw = int(c.get("w", 0.26) * W)
            ch = int(cw * c.get("aspect", 4 / 3))
            dur = self.t1 - self.t0 + 1
            clip = c["clip"]
            is_img = Path(clip).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
            dec = Decoder(clip, c.get("clip_start", 0), dur, (cw, ch), self.fps, image=is_img)
            r = int(min(cw, ch) * v["card_radius"])
            self.cards.append(dict(t=self.T(c["t"]), out=self.T(c["out"]) if "out" in c else None,
                                   cx=c.get("x", 0.5) * W, cy=c.get("y", 0.62) * H, w=cw, h=ch, dec=dec,
                                   mask=self.rounded_mask(cw, ch, r, v["card_feather"] * k)))

        px = s.get("pixels", {})
        self.pixels = None
        if px.get("enabled", v["pixels"]) and "t" in px:
            paths = px.get("paths", DEFAULT_PIXEL_PATHS)
            self.pixels = dict(t=self.T(px["t"]), out=self.T(px["out"]) if "out" in px else None,
                               polys=[bezier(np.asarray(p) * [W, H]) for p in paths],
                               block=int(px.get("block", 12) * k), width=px.get("width", 2),
                               travel=px.get("travel", 0.7), lag=px.get("lag", 0.25), stagger=px.get("stagger", 0.05),
                               jitter=px.get("jitter", 1.0), color=hex_rgb(px.get("color", v["accent"])))

        g = s.get("guide", {})
        self.guide = None
        if g.get("enabled", v["guide"]) and "t" in g:
            pts = g.get("path", [[0.04, 0.80], [0.50, 0.93], [0.96, 0.76]])
            self.guide = dict(t=self.T(g["t"]), out=self.T(g["out"]) if "out" in g else None,
                              poly=bezier(np.asarray(pts) * [W, H], 128), width=int(g.get("width", 6) * k),
                              travel=g.get("travel", 0.6), hold=g.get("hold", True),
                              color=hex_rgb(g.get("color", v["guide_color"] or v["accent"])))

        cam = s.get("camera", [])
        self.cam = [dict(t=self.T(c["t"]), scale=c.get("scale", 1.0), x=c.get("x", 0.5), y=c.get("y", 0.5),
                         ease=c.get("ease", "expo")) for c in cam]
        bg = s.get("background", "auto")
        self.bg = None if bg == "auto" else hex_rgb(bg)
        self.need_plate = any(c["scale"] < 1 for c in self.cam)
        if self.need_plate:  # 14:13-15:09: solid behind the footage, mask expansion < 0 + feather on the footage
            inset, feather = s.get("plate_inset", 0.02) * W, s.get("plate_feather", 0.05) * W
            m = Image.new("L", (W, H), 0)
            ImageDraw.Draw(m).rectangle([inset, inset, W - inset, H - inset], fill=255)
            m = m.filter(ImageFilter.GaussianBlur(feather / 2))
            self.plate_mask = (np.asarray(m, np.float32) / 255.0)[..., None]

    def rounded_mask(self, w, h, r, feather):
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        f = int(feather)
        box = [f // 2, f // 2, w - 1 - f // 2, h - 1 - f // 2]
        if r > 0:
            d.rounded_rectangle(box, radius=r, fill=255)
        else:
            d.rectangle(box, fill=255)
        return m.filter(ImageFilter.GaussianBlur(f / 2)) if f else m

    def make_glow(self, imgs):
        """Deep Glow stand-in: two blurred copies of the keyword, added as light (09:03-09:34)."""
        out = []
        for im, x, y in imgs:
            pad = int(im.height * 0.6)
            big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
            big.paste(im, (pad, pad), im)
            a = np.asarray(big, np.float32)
            col = a[..., :3] * (a[..., 3:] / 255.0)
            src = Image.fromarray(col.astype(np.uint8))
            g = (np.asarray(src.filter(ImageFilter.GaussianBlur(im.height * 0.05)), np.float32) * 1.0 +
                 np.asarray(src.filter(ImageFilter.GaussianBlur(im.height * 0.16)), np.float32) * 1.4)
            out.append((g, x - pad, y - pad))
        return out

    # -- per-frame layers -------------------------------------------------------------------------------
    def word_state(self, el, i, t):
        """(opacity, dx, dy, scale, blur_px) for word i of a text element at time t (s from segment start)."""
        v, k = self.v, self.k
        stagger = 0.06
        if el["role"] == "keyword":
            p = (t - el["t"]) / 0.45
            if p < 0:
                return None
            return (min(1.0, p * 6), 0, 0, pop_scale(v, p), 0)
        p = (t - el["t"] - i * stagger) / 0.35
        if p < 0:
            return None
        e = ease_out_cubic(p)
        if v["motion"] == "calm":  # TripleOneBars enter: fade + rise 50->0 px + blur 8->0 over 0.35 s
            return (e, 0, 50 * k * (1 - e), 1.0, 8 * k * (1 - e) / 2)
        if el["role"] == "line":  # 02:41-03:00: starts higher, comes down, opacity 0 -> 100, by words
            return (e, 0, -40 * k * (1 - e), 1.0, 0)
        return (e, -80 * k * (1 - e), 0, 1.0, 10 * k * (1 - e))  # sub, 04:21-04:45: from the left, blur 20 -> 0

    def exit_alpha(self, out, t):
        if out is None or t < out:
            return 1.0, 0.0
        p = clamp01((t - out) / 0.3)
        return 1 - p, -20 * self.k * ease_out_cubic(p)

    def draw_text(self, world, glow_acc, t):
        for el in self.text:
            ea, lift = self.exit_alpha(el["out"], t)
            if ea <= 0:
                continue
            for i, (im, x, y) in enumerate(el["words"]):
                st = self.word_state(el, i, t)
                if st is None:
                    continue
                op, dx, dy, sc, blur = st
                op *= ea
                if op <= 0.01 or sc <= 0.01:
                    continue
                w = im
                if blur > 0.3:
                    w = w.filter(ImageFilter.GaussianBlur(blur))
                if abs(sc - 1) > 1e-3:
                    nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
                    w = w.resize((nw, nh), Image.BICUBIC)
                if op < 0.999:
                    a = w.getchannel("A").point(lambda q, o=op: int(q * o))
                    w = w.copy()
                    w.putalpha(a)
                cx, cy = x + im.width / 2 + dx, y + im.height / 2 + dy + lift
                world.alpha_composite(w, (int(cx - w.width / 2), int(cy - w.height / 2)))
                if el["glow"] is not None:
                    # Glow exposure: 0 at the start, max at the pop's peak, back to 0 (09:19-09:34)
                    p = (t - el["t"]) / 0.45
                    peak = OVERSHOOT_KEYS[1][0]
                    gi = (p / peak if p < peak else max(0.0, 1 - (p - peak) / 1.2)) * ea
                    if gi > 0.01:
                        g, gx, gy = el["glow"][i]
                        if abs(sc - 1) > 1e-3:
                            gimg = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize(
                                (max(1, int(g.shape[1] * sc)), max(1, int(g.shape[0] * sc))), Image.BILINEAR)
                            g = np.asarray(gimg, np.float32) * (g.max() / 255.0 if g.max() > 255 else 1)
                        gcx, gcy = gx + el["glow"][i][0].shape[1] / 2, gy + el["glow"][i][0].shape[0] / 2 + lift
                        glow_acc.append((g * gi, int(gcx - g.shape[1] / 2), int(gcy - g.shape[0] / 2)))

    def draw_cards(self, world, t, frame_idx):
        v, k = self.v, self.k
        for c in self.cards:
            p = (t - c["t"]) / 0.45
            if p < 0:
                continue
            ea, lift = self.exit_alpha(c["out"], t)
            if ea <= 0:
                continue
            sc = pop_scale(v, p)
            if v["motion"] == "calm":
                lift += 50 * k * (1 - ease_out_cubic(p))
            if sc <= 0.01:
                continue
            fr = Image.fromarray(c["dec"].frame(frame_idx)).convert("RGB")
            # 09:51-10:25: blurry at first, blur -> 0 as it grows; exposure ~+2 -> 0
            e = ease_out_cubic(p / 0.8)
            blur = v["card_blur"] * k * (1 - e) / 2
            if blur > 0.3:
                fr = fr.filter(ImageFilter.GaussianBlur(blur))
            if v["card_flash"]:
                gain = 1 + 3 * (1 - e)
                if gain > 1.01:
                    fr = Image.fromarray(np.clip(np.asarray(fr, np.float32) * gain, 0, 255).astype(np.uint8))
            nw, nh = max(1, int(c["w"] * sc)), max(1, int(c["h"] * sc))
            cx, cy = c["cx"], c["cy"] + lift
            alpha = min(1.0, p * 5) * ea if v["motion"] == "overshoot" else ease_out_cubic(p) * ea
            if v["card_halo"]:  # 05:51-06:28: a blurred, bigger copy behind the card gives the soft edge
                hw, hh = int(nw * 1.08), int(nh * 1.06)
                halo = fr.resize((hw, hh), Image.BILINEAR).filter(ImageFilter.GaussianBlur(14 * k))
                hm = c["mask"].resize((hw, hh), Image.BILINEAR).filter(ImageFilter.GaussianBlur(12 * k))
                hm = hm.point(lambda q, o=alpha * 0.55: int(q * o))
                halo.putalpha(hm)
                world.alpha_composite(halo, (int(cx - hw / 2), int(cy - hh / 2)))
            card = fr.resize((nw, nh), Image.BICUBIC)
            m = c["mask"].resize((nw, nh), Image.BILINEAR)
            if alpha < 0.999:
                m = m.point(lambda q, o=alpha: int(q * o))
            card.putalpha(m)
            world.alpha_composite(card, (int(cx - nw / 2), int(cy - nh / 2)))

    def draw_pixels(self, world, t, frame_idx):
        px = self.pixels
        if not px or t < px["t"]:
            return
        ea, _ = self.exit_alpha(px["out"], t)
        if ea <= 0:
            return
        b, W, H = px["block"], self.W, self.H
        low = Image.new("L", (W // b + 1, H // b + 1), 0)
        d = ImageDraw.Draw(low)
        rng = random.Random(frame_idx // 2)  # Turbulent Displace stand-in: new jitter every 2 frames
        for n, poly in enumerate(px["polys"]):
            tt = t - px["t"] - n * px["stagger"]
            end = ease_out_cubic(tt / px["travel"])
            start = ease_out_cubic((tt - px["lag"]) / px["travel"])  # Trim Paths: End 0->100, Start follows
            seg = trim(poly, start, end)
            if seg is None:
                continue
            j = px["jitter"]
            pts = [(x / b + rng.uniform(-j, j), y / b + rng.uniform(-j, j)) for x, y in seg]
            d.line(pts, fill=255, width=max(1, int(px["width"])))
        if not low.getbbox():
            return
        m = low.resize((low.width * b, low.height * b), Image.NEAREST).crop((0, 0, W, H))  # Mosaic
        if ea < 1:
            m = m.point(lambda q: int(q * ea))
        layer = Image.new("RGBA", (W, H), px["color"] + (0,))
        layer.putalpha(m)
        world.alpha_composite(layer)

    def draw_guide(self, world, t):
        g = self.guide
        if not g or t < g["t"]:
            return
        ea, _ = self.exit_alpha(g["out"], t)
        tt = t - g["t"]
        end = ease_out_cubic(tt / g["travel"])
        start = 0.0 if g["hold"] else ease_out_cubic((tt - 0.3) / g["travel"])
        seg = trim(g["poly"], start, end)
        if seg is None or ea <= 0:
            return
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).line([tuple(p) for p in seg], fill=g["color"] + (int(255 * ea),), width=g["width"],
                                   joint="curve")
        world.alpha_composite(layer)

    def camera_at(self, t):
        cam = self.cam
        if not cam:
            return 1.0, 0.5, 0.5
        if t <= cam[0]["t"]:
            c = cam[0]
            return c["scale"], c["x"], c["y"]
        for a, b in zip(cam, cam[1:]):
            if t <= b["t"]:
                p = (t - a["t"]) / max(1e-6, b["t"] - a["t"])
                # 13:15-13:50: speed graph, very fast at the start then slowing down = exponential ease-out
                e = {"expo": ease_out_expo, "cubic": ease_out_cubic, "inout": ease_in_out, "linear": clamp01}[b["ease"]](p)
                return (a["scale"] + (b["scale"] - a["scale"]) * e, a["x"] + (b["x"] - a["x"]) * e,
                        a["y"] + (b["y"] - a["y"]) * e)
        c = cam[-1]
        return c["scale"], c["x"], c["y"]

    def compose(self, t, frame_idx, base):
        """One sample at time t: the world (footage + graphics) through the camera."""
        W, H = self.W, self.H
        if self.overlay_only:
            world = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        else:
            if self.need_plate:
                bgc = np.asarray(self.bg, np.float32)
                arr = base.astype(np.float32) * self.plate_mask + bgc * (1 - self.plate_mask)
                world = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
            else:
                world = Image.fromarray(base).convert("RGBA")
        # Layer order (bottom -> top): footage, pixels (12:50 "move it to the background"), guide line,
        # cards ("behind our text", 08:45), text.
        self.draw_pixels(world, t, frame_idx)
        self.draw_guide(world, t)
        self.draw_cards(world, t, frame_idx)
        glow = []
        self.draw_text(world, glow, t)
        if glow:
            arr = np.asarray(world, np.float32).copy()
            for g, gx, gy in glow:
                x0, y0 = max(0, gx), max(0, gy)
                x1, y1 = min(W, gx + g.shape[1]), min(H, gy + g.shape[0])
                if x1 <= x0 or y1 <= y0:
                    continue
                sub = g[y0 - gy:y1 - gy, x0 - gx:x1 - gx]
                arr[y0:y1, x0:x1, :3] += sub
                if self.overlay_only:
                    arr[y0:y1, x0:x1, 3] = np.maximum(arr[y0:y1, x0:x1, 3], sub.max(axis=2))
            world = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
        if self.overlay_only:
            return np.asarray(world)
        s, cx, cy = self.camera_at(t)
        rgb = world.convert("RGB")
        if abs(s - 1) > 1e-4 or abs(cx - 0.5) > 1e-4 or abs(cy - 0.5) > 1e-4:
            a = 1 / s
            rgb = rgb.transform((W, H), Image.AFFINE, (a, 0, cx * W - W * a / 2, 0, a, cy * H - H * a / 2),
                                resample=Image.BILINEAR, fillcolor=tuple(self.bg))
        return np.asarray(rgb)

    # -- output ------------------------------------------------------------------------------------------
    def render(self, out, preview=None):
        W, H, fps = self.W, self.H, self.fps
        grade = "" if self.overlay_only else grade_filter(self.spec.get("grade", {}))
        dec = None if self.overlay_only else Decoder(self.src, self.t0, self.t1 - self.t0 + 1, (W, H), fps, extra_vf=grade)
        if dec is not None and self.bg is None:  # "a solid the same color as the background" (14:13)
            f0 = dec.frame(0).astype(np.float32)
            edge = np.concatenate([f0[:20].reshape(-1, 3), f0[-20:].reshape(-1, 3),
                                   f0[:, :20].reshape(-1, 3), f0[:, -20:].reshape(-1, 3)])
            self.bg = tuple(int(c) for c in np.median(edge, axis=0))
        if self.bg is None:
            self.bg = (10, 10, 10)
        mb = int(self.spec.get("motion_blur", self.v["motion_blur"]) or 1)
        if preview is not None:
            i = int(round((preview - self.t0) * fps))
            base = dec.frame(i) if dec else None
            img = self.compose(i / fps, i, base)
            Image.fromarray(img).save(out)
            for d in [dec] + [c["dec"] for c in self.cards]:
                if d:
                    d.close()
            return
        if self.overlay_only:
            enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", f"{fps}",
                   "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", out]
            audio_cmd = None
        else:
            tmpv = out + ".video.mp4"
            enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{fps}",
                   "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", tmpv]
        p = subprocess.Popen(enc, stdin=subprocess.PIPE)
        for i in range(self.nframes):
            base = dec.frame(i) if dec else None
            if mb > 1:  # motion blur (16:06): average sub-frame samples over a 180-degree shutter
                acc = np.zeros((H, W, 4 if self.overlay_only else 3), np.float32)
                for j in range(mb):
                    acc += self.compose((i + 0.5 * j / mb) / fps, i, base)
                frame = (acc / mb).astype(np.uint8)
            else:
                frame = self.compose(i / fps, i, base)
            p.stdin.write(frame.tobytes())
            if i % 30 == 0:
                print(f"frame {i}/{self.nframes}", file=sys.stderr, flush=True)
        p.stdin.close()
        p.wait()
        if dec:
            dec.close()
        for c in self.cards:
            c["dec"].close()
        if not self.overlay_only:
            self.mux_audio(tmpv, out)
            os.remove(tmpv)

    def sfx_events(self):
        """'Whenever something moves it gets a sound' (16:21): whoosh on camera moves, UI sounds on pop-ups."""
        s = self.spec.get("sound", {})
        ev = [dict(file=e["file"], t=self.T(e["t"]), gain=e.get("gain_db", -10)) for e in s.get("sfx", [])]
        auto = s.get("auto", {})
        if auto.get("whoosh"):
            for a, b in zip(self.cam, self.cam[1:]):
                if abs(a["scale"] - b["scale"]) > 0.05:
                    ev.append(dict(file=auto["whoosh"], t=a["t"], gain=auto.get("whoosh_db", -8)))
        if auto.get("ui"):
            for el in self.text:
                ev.append(dict(file=auto["ui"], t=el["t"], gain=auto.get("ui_db", -14)))
            for c in self.cards:
                ev.append(dict(file=auto["ui"], t=c["t"], gain=auto.get("ui_db", -14) - 2))
        if auto.get("pixels") and self.pixels:
            ev.append(dict(file=auto["pixels"], t=self.pixels["t"], gain=auto.get("pixels_db", -16)))
        return [e for e in ev if 0 <= e["t"] < self.t1 - self.t0], s

    def mux_audio(self, video, out):
        ev, s = self.sfx_events()
        tmp = tempfile.mkdtemp()
        inputs, chains, labels = [], [], []
        n = 1
        if self.info["audio"] and s.get("voice", True):
            inputs += ["-ss", f"{self.t0}", "-t", f"{self.t1 - self.t0}", "-i", self.src]
            chains.append(f"[{n}:a]aresample=48000,volume={s.get('voice_db', 0)}dB[a{n}]")
            labels.append(f"[a{n}]")
            n += 1
        if s.get("music"):
            inputs += ["-stream_loop", "-1", "-t", f"{self.t1 - self.t0}", "-i", s["music"]]
            chains.append(f"[{n}:a]aresample=48000,volume={s.get('music_db', -20)}dB,"
                          f"afade=t=out:st={max(0, self.t1 - self.t0 - 1)}:d=1[a{n}]")
            labels.append(f"[a{n}]")
            n += 1
        for e in ev:
            f = synth_sfx(e["file"], tmp)
            ms = int(e["t"] * 1000)
            inputs += ["-i", f]
            chains.append(f"[{n}:a]aresample=48000,volume={e['gain']}dB,adelay={ms}|{ms}[a{n}]")
            labels.append(f"[a{n}]")
            n += 1
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", video, *inputs]
        if labels:
            fc = ";".join(chains) + f";{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=longest," \
                 f"alimiter=limit=0.95,apad[aout]" if len(labels) > 1 else \
                 ";".join(chains) + f";{labels[0]}apad[aout]"
            cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[aout]", "-shortest", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", out]
        else:
            cmd += ["-c", "copy", out]
        run(cmd)
        shutil.rmtree(tmp, ignore_errors=True)


def synth_sfx(name, tmp):
    """'synth:whoosh' / 'synth:ui' / 'synth:tick' are placeholder sounds made with ffmpeg, for tests and
    drafts only. Final edits use licensed library sounds (the tutorial uses Epidemic Sound)."""
    if not name.startswith("synth:"):
        return name
    kind = name[6:]
    out = os.path.join(tmp, f"{kind}.wav")
    if os.path.exists(out):
        return out
    graphs = {
        "whoosh": "anoisesrc=d=0.6:c=pink:a=0.6,highpass=f=300,lowpass=f=5000,"
                  "afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.25",
        "ui": "sine=f=1800:d=0.09,volume=0.6,afade=t=out:st=0.02:d=0.07",
        "tick": "sine=f=3200:d=0.04,afade=t=out:st=0.005:d=0.035",
    }
    if kind not in graphs:
        sys.exit(f"unknown synth sound {name}; use synth:whoosh, synth:ui or synth:tick")
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", graphs[kind], "-ar", "48000", "-ac", "2", out])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--words", help="Deepgram-shaped words JSON for 'word:X' times")
    ap.add_argument("--preview", type=float, help="render one frame at this source time to a PNG")
    ap.add_argument("--overlay-only", action="store_true", help="graphics only, with alpha (ProRes 4444)")
    ap.add_argument("--out", help="override the spec's out path")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    base = Path(a.spec).resolve().parent
    for key in ("source",):
        spec[key] = str((base / spec[key]).resolve())
    for c in spec.get("cards", []):
        c["clip"] = str((base / c["clip"]).resolve())
    snd = spec.get("sound", {})
    for e in snd.get("sfx", []):
        if not e["file"].startswith("synth:"):
            e["file"] = str((base / e["file"]).resolve())
    for k_ in ("whoosh", "ui", "pixels"):
        if snd.get("auto", {}).get(k_) and not snd["auto"][k_].startswith("synth:"):
            snd["auto"][k_] = str((base / snd["auto"][k_]).resolve())
    if snd.get("music"):
        snd["music"] = str((base / snd["music"]).resolve())
    words = []
    if a.words:
        j = json.loads(Path(a.words).read_text())
        words = j["results"]["channels"][0]["alternatives"][0]["words"] if "results" in j else j
    out = a.out or str((base / spec.get("out", "pixel_style_out.mp4")).resolve())
    if a.overlay_only and not a.out:
        out = str(Path(out).with_suffix("")) + ".overlay.mov"
    if Path(out).resolve() == Path(spec["source"]).resolve():
        sys.exit("refusing to overwrite the source")
    ps = PixelStyle(spec, words, overlay_only=a.overlay_only)
    if a.preview is not None:
        png = str(Path(out).with_suffix("")) + f".{a.preview:.2f}.png"
        ps.render(png, preview=a.preview)
        print(png)
        return
    ps.render(out)
    print(out)


if __name__ == "__main__":
    main()
