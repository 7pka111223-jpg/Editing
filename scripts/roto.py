#!/usr/bin/env python3
"""Rotoscope ANY object in a video (product, pet, hand, person, prop) with SAM 2.1, from points or a box.

People-only cutouts are faster and softer with scripts/matte.py (RobustVideoMatting). Use this one when
the subject is not a person, when only one of several people should be cut out, or when RVM grabs too much.

The loop for an agent:
    PY=vendor/.venvs/roto/bin/python            # Windows: vendor\\.venvs\\roto\\Scripts\\python.exe
    $PY scripts/roto.py in.mp4 --grid f0.png                      # 1. frame 0 with a labelled 100 px grid
    #                                                               2. look at f0.png, pick points / a box
    $PY scripts/roto.py in.mp4 --point 540,1100 --check chk.png   # 3. track; contact sheet to look at
    $PY scripts/roto.py in.mp4 --point 540,1100 --neg 300,400 \\
        --alpha-mov cut.mov --webm cut.webm --matte matte.mp4     # 4. deliver

Prompts (all in source pixels, on --frame, default 0):
    --point X,Y    on the subject (repeatable)        --neg X,Y   on something to leave out (repeatable)
    --box X0,Y0,X1,Y1   a box around the subject       --obj "p=X,Y;n=X,Y;box=X0,Y0,X1,Y1"  another object
All objects are merged into one alpha. Tracking runs forwards and backwards from --frame.

Outputs (never overwrite): --alpha-mov ProRes 4444 + alpha + original audio (editors, ffmpeg overlay),
--webm VP9 with alpha (HyperFrames / browsers), --matte greyscale H.264, --masks-dir PNG per frame,
--check a contact sheet of 6 frames on a checkerboard. --start/--duration trim first (do it: SAM 2 keeps
every frame in RAM at 1024x1024, ~12 MB each). --feather softens the edge (px of blur on the alpha).
Weights: vendor/models/sam2.1_hiera_<model>.pt, fetched once from Meta's CDN (Apache-2.0).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
CDN = "https://dl.fbaipublicfiles.com/segment_anything_2/092824/"
MODELS = {"tiny": "t", "small": "s", "base_plus": "b+", "large": "l"}
# Windows STATUS_DLL_INIT_FAILED: seen intermittently on a managed laptop when a child process starts
# (security scanning / desktop-heap pressure), not caused by the command. Retrying the launch fixes it.
DLL_INIT_FAILED = 0xC0000142


def ff_run(cmd, tries=5):
    for k in range(tries):
        r = subprocess.run(cmd)
        if r.returncode != DLL_INIT_FAILED:
            break
        print(f"ffmpeg failed to start (0xC0000142), retry {k + 1}", file=sys.stderr)
        time.sleep(1 + k)
    if r.returncode:
        raise subprocess.CalledProcessError(r.returncode, cmd)


def ff_popen(cmd, tries=5, **kw):
    for k in range(tries):
        p = subprocess.Popen(cmd, **kw)
        try:
            if p.wait(timeout=0.5) != DLL_INIT_FAILED:
                return p
        except subprocess.TimeoutExpired:
            return p
        print(f"ffmpeg failed to start (0xC0000142), retry {k + 1}", file=sys.stderr)
        time.sleep(1 + k)
    raise SystemExit("ffmpeg could not start (0xC0000142) after retries")


def weights(model: str) -> Path:
    path = ROOT / "vendor" / "models" / f"sam2.1_hiera_{model}.pt"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".part")
        print(f"downloading {path.name} ...", file=sys.stderr)
        urllib.request.urlretrieve(CDN + path.name, tmp)
        tmp.rename(path)
    return path


def probe(src: str):
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0",
           "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", src]
    for k in range(5):
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != DLL_INIT_FAILED:
            break
        time.sleep(1 + k)
    if r.returncode:
        raise SystemExit(f"ffprobe failed on {src}: {r.stderr.decode(errors='replace').strip()}")
    s = json.loads(r.stdout)["streams"][0]
    return s["width"], s["height"], s["r_frame_rate"]


def trim(a):
    t = []
    if a.start:
        t += ["-ss", str(a.start)]
    if a.duration:
        t += ["-t", str(a.duration)]
    return t


def xy(s, n):
    v = [float(x) for x in s.split(",")]
    if len(v) != n:
        raise argparse.ArgumentTypeError(f"expected {n} comma-separated numbers, got {s!r}")
    return v


def parse_objects(a):
    objs = []
    if a.point or a.neg or a.box:
        objs.append({"p": [xy(p, 2) for p in a.point], "n": [xy(p, 2) for p in a.neg],
                     "box": xy(a.box, 4) if a.box else None})
    for spec in a.obj:
        o = {"p": [], "n": [], "box": None}
        for part in filter(None, (x.strip() for x in spec.split(";"))):
            k, v = part.split("=", 1)
            if k == "p":
                o["p"].append(xy(v, 2))
            elif k == "n":
                o["n"].append(xy(v, 2))
            elif k == "box":
                o["box"] = xy(v, 4)
            else:
                raise SystemExit(f"--obj: unknown key {k!r} (use p=, n=, box=)")
        objs.append(o)
    for o in objs:
        if not o["p"] and o["box"] is None:
            raise SystemExit("each object needs at least one --point / p= or a --box / box=")
    return objs


def checker(w, h, s=32):
    y, x = np.mgrid[0:h, 0:w]
    c = (((x // s) + (y // s)) % 2).astype(np.float32)
    return (0.55 + 0.25 * c)[..., None] * np.array([1.0, 0.75, 1.0], np.float32)  # pinkish, never in footage


def write_grid(a, w, h):
    tmp = tempfile.mkdtemp(prefix="roto-grid-")
    try:
        f = os.path.join(tmp, "f.png")
        seek = (a.start or 0) + a.frame_time
        ff_run(["ffmpeg", "-v", "error", "-ss", str(seek), "-i", a.input, "-frames:v", "1", f])
        im = Image.open(f).convert("RGB")
        d = ImageDraw.Draw(im)
        for x in range(0, w, 100):
            d.line([(x, 0), (x, h)], fill=(255, 0, 0) if x % 500 == 0 else (255, 255, 0), width=2 if x % 500 == 0 else 1)
            d.text((x + 3, 3), str(x), fill=(255, 255, 0))
        for y in range(0, h, 100):
            d.line([(0, y), (w, y)], fill=(255, 0, 0) if y % 500 == 0 else (255, 255, 0), width=2 if y % 500 == 0 else 1)
            d.text((3, y + 3), str(y), fill=(255, 255, 0))
        im.save(a.grid)
        print(f"grid written: {a.grid} ({w}x{h}; red lines every 500 px)", file=sys.stderr)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--grid", help="write the prompt frame with a labelled pixel grid, then exit")
    ap.add_argument("--point", action="append", default=[], help="X,Y on the subject")
    ap.add_argument("--neg", action="append", default=[], help="X,Y to exclude")
    ap.add_argument("--box", help="X0,Y0,X1,Y1 around the subject")
    ap.add_argument("--obj", action="append", default=[], help='another object: "p=X,Y;n=X,Y;box=X0,Y0,X1,Y1"')
    ap.add_argument("--frame", type=int, default=0, help="frame index (after trimming) the prompts are on")
    ap.add_argument("--start", type=float, help="trim: start second")
    ap.add_argument("--duration", type=float, help="trim: length in seconds")
    ap.add_argument("--model", choices=list(MODELS), default="small")
    ap.add_argument("--device", choices=["auto", "cuda", "mps", "cpu"], default="auto", help="auto = cuda, then mps (Apple Silicon), then cpu")
    ap.add_argument("--feather", type=float, default=1.0, help="gaussian blur sigma on the alpha, px (0 = off)")
    ap.add_argument("--hard", action="store_true", help="binary mask instead of SAM's soft edge")
    ap.add_argument("--alpha-mov")
    ap.add_argument("--webm")
    ap.add_argument("--matte")
    ap.add_argument("--masks-dir")
    ap.add_argument("--check", help="contact sheet PNG: 6 frames of the cutout on a checkerboard")
    a = ap.parse_args()

    w, h, fps = probe(a.input)
    num, den = (int(x) for x in fps.split("/")) if "/" in fps else (float(fps), 1)
    a.frame_time = a.frame * den / num
    if a.grid:
        if Path(a.grid).exists():
            ap.error(f"{a.grid} exists; refusing to overwrite")
        return write_grid(a, w, h)

    outs = [p for p in (a.alpha_mov, a.webm, a.matte, a.check) if p]
    if not outs and not a.masks_dir:
        ap.error("give at least one of --alpha-mov, --webm, --matte, --masks-dir, --check (or --grid)")
    for p in outs + ([a.masks_dir] if a.masks_dir else []):
        if Path(p).exists():
            ap.error(f"{p} exists; refusing to overwrite")
    objs = parse_objects(a)

    if sys.platform == "darwin":
        os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")   # read when torch loads: unsupported ops fall back to CPU
    import torch
    from sam2.build_sam import build_sam2_video_predictor
    from devices import available, pick_device

    dev = pick_device(a.device, *available(torch))
    work = tempfile.mkdtemp(prefix="roto-")
    try:
        frames = os.path.join(work, "frames")
        os.makedirs(frames)
        ff_run(["ffmpeg", "-v", "error", *trim(a), "-i", a.input, "-fps_mode", "passthrough",
                "-q:v", "2", "-start_number", "0", os.path.join(frames, "%05d.jpg")])
        n = len(os.listdir(frames))
        if n == 0:
            raise SystemExit("no frames decoded (check --start/--duration)")
        if not 0 <= a.frame < n:
            raise SystemExit(f"--frame {a.frame} is outside the clip (0..{n - 1})")
        print(f"{n} frames {w}x{h} @ {fps}, model {a.model}, device {dev}", file=sys.stderr)

        pred = build_sam2_video_predictor(f"configs/sam2.1/sam2.1_hiera_{MODELS[a.model]}.yaml",
                                          str(weights(a.model)), device=dev)
        alpha = np.zeros((n, h, w), np.uint8)
        amp = torch.autocast("cuda", dtype=torch.bfloat16) if dev == "cuda" else torch.autocast("cpu", enabled=False)
        with torch.inference_mode(), amp:
            st = pred.init_state(video_path=frames, offload_video_to_cpu=True, offload_state_to_cpu=(dev == "cpu"))
            for i, o in enumerate(objs, start=1):
                pts = o["p"] + o["n"]
                kw = {}
                if pts:
                    kw["points"] = np.array(pts, np.float32)
                    kw["labels"] = np.array([1] * len(o["p"]) + [0] * len(o["n"]), np.int32)
                if o["box"] is not None:
                    kw["box"] = np.array(o["box"], np.float32)
                pred.add_new_points_or_box(st, frame_idx=a.frame, obj_id=i, **kw)
            for reverse in (False, True):
                if reverse and a.frame == 0:
                    continue
                for f, _ids, logits in pred.propagate_in_video(st, start_frame_idx=a.frame, reverse=reverse):
                    lg = logits[:, 0].float()
                    m = (lg > 0).float() if a.hard else torch.sigmoid(lg)
                    alpha[f] = (m.max(0).values * 255).round().byte().cpu().numpy()
                    if f % 25 == 0:
                        print(f"tracked frame {f}", file=sys.stderr)
        del pred, st
        if dev == "cuda":
            torch.cuda.empty_cache()
        elif dev == "mps":
            torch.mps.empty_cache()

        if a.feather > 0:
            for i in range(n):
                alpha[i] = np.asarray(Image.fromarray(alpha[i]).filter(ImageFilter.GaussianBlur(a.feather)))
        empty = [i for i in range(n) if alpha[i].max() < 128]
        if empty:
            print(f"WARNING: subject lost on {len(empty)} frame(s), first {empty[:10]}: add a prompt on one of "
                  f"them (--frame N) or more points", file=sys.stderr)

        if a.masks_dir:
            os.makedirs(a.masks_dir)
            for i in range(n):
                Image.fromarray(alpha[i]).save(os.path.join(a.masks_dir, f"{i:05d}.png"))

        def enc(path, pix, args, audio=False):
            cmd = ["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{w}x{h}", "-r", fps, "-i", "-"]
            if audio:
                cmd += [*trim(a), "-i", a.input, "-map", "0:v", "-map", "1:a?", "-shortest"]
            return ff_popen(cmd + args + [path], stdin=subprocess.PIPE)

        procs = []
        if a.alpha_mov:
            procs.append(("rgba", enc(a.alpha_mov, "rgba", ["-c:v", "prores_ks", "-profile:v", "4444",
                                                            "-pix_fmt", "yuva444p10le", "-c:a", "pcm_s16le"], True)))
        if a.webm:
            procs.append(("rgba", enc(a.webm, "rgba", ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0",
                                                       "-crf", "30", "-c:a", "libopus"], True)))
        if a.matte:
            procs.append(("gray", enc(a.matte, "gray", ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16"])))
        picks = set(np.linspace(0, n - 1, 6).round().astype(int).tolist()) if a.check else set()
        sheet = []
        if procs or picks:
            rd = ff_popen(["ffmpeg", "-v", "error", *trim(a), "-i", a.input, "-fps_mode", "passthrough",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
            bg = checker(w, h) if picks else None
            for i in range(n):
                buf = rd.stdout.read(w * h * 3)
                if len(buf) < w * h * 3:
                    print(f"WARNING: source ended at frame {i} of {n}", file=sys.stderr)
                    break
                rgb = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
                al = alpha[i]
                for kind, p in procs:
                    p.stdin.write(np.dstack([rgb, al]).tobytes() if kind == "rgba" else al.tobytes())
                if i in picks:
                    k = al[..., None].astype(np.float32) / 255
                    comp = (rgb.astype(np.float32) / 255 * k + bg * (1 - k)) * 255
                    sheet.append(Image.fromarray(comp.clip(0, 255).astype(np.uint8)))
            rd.stdout.close()
            rd.wait()
        bad = 0
        for _, p in procs:
            p.stdin.close()
            bad |= p.wait()
        if sheet:
            tw = 360
            th = round(h * tw / w)
            board = Image.new("RGB", (tw * len(sheet), th), "black")
            for j, im in enumerate(sheet):
                board.paste(im.resize((tw, th)), (j * tw, 0))
            board.save(a.check)
        print(f"rotoscoped {n} frames, {len(objs)} object(s); wrote {', '.join(outs + ([a.masks_dir] if a.masks_dir else []))}",
              file=sys.stderr)
        sys.exit(1 if bad else 0)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
