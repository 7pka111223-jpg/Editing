"""prep(reel_json, matte_fn=None) -> {"frames": n, "cut_frames": [...], "matte_frames": [...]}

Writes under TOB_MEDIA/<name>/work/ (0-based frame numbers, frame i = reel time i/30):
  plate/%05d.jpg   1080x1920, 30 fps CFR, SDR BT.709 (HDR tone-mapped with zscale when the source is HDR)
  cut/%05d.png     RGBA person cut-out, only frames inside plate.cutout_ranges
  matte/%05d.png   greyscale alpha for cutout_ranges + every muscles[] beat with mode "body"
Mattes come from scripts/matte.py (RVM) or, when plate.matte == "sam", scripts/roto.py (plate.sam_args
holds its prompts). `matte_fn(PIL RGB image) -> PIL "L" alpha` replaces both (tests, custom mattes).
Interpreter for the matte tools: env TOB_ROTO_PY, default vendor/.venvs/roto/bin/python (Windows: Scripts/python.exe).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

SK = Path(__file__).resolve().parents[1]
REPO = SK.parents[2]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(SK / "engine"))
from roto import ff_run  # noqa: E402  (retries ffmpeg on 0xC0000142)
from tobenv import load_reel, media_root, roto_python  # noqa: E402

FPS = 30
HDR_TRC = ("smpte2084", "arib-std-b67")
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,tonemap=hable:desat=0,"
           "zscale=p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer,color_space,color_primaries:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True)
    j = json.loads(r.stdout)
    s0 = (j.get("streams") or [{}])[0]
    return {"trc": s0.get("color_transfer", ""), "space": s0.get("color_space", ""), "prim": s0.get("color_primaries", ""),
            "duration": float(j.get("format", {}).get("duration") or 0)}


def _colour_chain(info):
    """Always normalise to SDR BT.709: HDR is tone-mapped; SDR is converted from its tagged matrix/primaries
    (untagged is assumed BT.709). The JPEG stage (yuvj420p, JFIF = BT.601 matrix) is what browsers decode."""
    if info["trc"] in HDR_TRC:
        return TONEMAP
    pin = {"bt2020": "2020", "smpte170m": "170m", "bt470bg": "470bg"}.get(info["prim"], "709")
    min_ = {"bt2020nc": "2020_ncl", "smpte170m": "170m", "bt470bg": "470bg"}.get(info["space"], "709")
    tin = {"smpte170m": "601", "bt470bg": "601"}.get(info["trc"], "709")
    return f"zscale=min={min_}:pin={pin}:tin={tin}:rin=tv:m=bt709:p=bt709:t=bt709:r=tv,format=yuv420p"


def _frames(a, b, n):
    return set(range(max(0, round(a * FPS)), min(n, round(b * FPS))))


def _runs(frames):
    out, start, prev = [], None, None
    for f in sorted(frames):
        if start is None:
            start = prev = f
        elif f == prev + 1:
            prev = f
        else:
            out.append((start, prev + 1))
            start = prev = f
    if start is not None:
        out.append((start, prev + 1))
    return out


def _source(reel, reel_json):
    v = Path(reel["source"]["video"])
    for c in ([v] if v.is_absolute() else [reel_json.parent / v, media_root() / reel["name"] / v]):
        if c.exists():
            return c
    raise FileNotFoundError(f"source video not found: {v}")


def has_zscale(filters_listing):
    """True when `ffmpeg -filters` output lists the zscale filter (needs ffmpeg built with zimg)."""
    return any(len(p) > 1 and p[1] == "zscale" for p in (line.split() for line in filters_listing.splitlines()))


def require_zscale():
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    if not has_zscale(out):
        raise RuntimeError("this ffmpeg has no zscale filter (built without zimg), which plate colour conversion needs. "
                           "macOS: brew install ffmpeg-full, then put \"$(brew --prefix ffmpeg-full)/bin\" first on PATH.")


def _extract_plate(src, reel, work, n):
    require_zscale()
    d = work / "plate"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    info = probe(src)
    vf = [_colour_chain(info)]
    w, h = reel.get("size", [1080, 1920])
    vf += [f"fps={FPS}", f"scale={w}:{h}:force_original_aspect_ratio=increase", f"crop={w}:{h}",
           "tpad=stop_mode=clone:stop_duration=2",
           "scale=in_range=tv:out_range=pc:in_color_matrix=bt709:out_color_matrix=smpte170m", "format=yuvj420p"]
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(reel["source"].get("in", 0)), "-i", str(src),
           "-an", "-vf", ",".join(vf), "-frames:v", str(n), "-q:v", "2", "-start_number", "0",
           str(d / "%05d.jpg")]
    ff_run(cmd)


def _roto_py():
    return roto_python(REPO)


def _tool_run(plate_cfg, work, a, b, tmp):
    """Run matte.py / roto.py on plate frames [a,b); returns dir of RGBA PNGs numbered from 0."""
    clip = tmp / "in.mp4"
    ff_run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-start_number", str(a),
            "-i", str(work / "plate" / "%05d.jpg"), "-frames:v", str(b - a),
            "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(clip)])
    mov = tmp / "cut.mov"
    if plate_cfg.get("matte") == "sam":
        cmd = [_roto_py(), str(REPO / "scripts" / "roto.py"), str(clip), *plate_cfg.get("sam_args", []),
               "--alpha-mov", str(mov)]
    else:
        cmd = [_roto_py(), str(REPO / "scripts" / "matte.py"), str(clip), "--alpha-mov", str(mov)]
    subprocess.run(cmd, check=True)
    out = tmp / "png"
    out.mkdir()
    ff_run(["ffmpeg", "-y", "-v", "error", "-i", str(mov), "-pix_fmt", "rgba", "-start_number", "0",
            str(out / "%05d.png")])
    return out


def prep(reel_json, matte_fn=None):
    reel_json = Path(reel_json)
    reel = load_reel(reel_json)
    src = _source(reel, reel_json)
    s = reel["source"]
    dur = reel.get("duration") or ((s["out"] - s.get("in", 0)) if "out" in s else probe(src)["duration"] - s.get("in", 0))
    n = round(dur * FPS)
    work = media_root() / reel["name"] / "work"
    _extract_plate(src, reel, work, n)

    plate_cfg = reel.get("plate") or {}
    cut = set()
    for a, b in plate_cfg.get("cutout_ranges", []):
        cut |= _frames(a, b, n)
    matte = set(cut)
    for m in reel.get("muscles", []):
        if m.get("mode") == "body":
            matte |= _frames(m["in"], m["out"], n)
    for sub in ("cut", "matte"):
        shutil.rmtree(work / sub, ignore_errors=True)
        if matte:
            (work / sub).mkdir(parents=True)

    for a, b in _runs(matte):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            png = None if matte_fn else _tool_run(plate_cfg, work, a, b, tmp)
            for f in range(a, b):
                if matte_fn:
                    rgb = Image.open(work / "plate" / f"{f:05d}.jpg").convert("RGB")
                    alpha = matte_fn(rgb).convert("L")
                else:
                    rgba = Image.open(png / f"{f - a:05d}.png").convert("RGBA")
                    rgb, alpha = rgba.convert("RGB"), rgba.getchannel("A")
                alpha.save(work / "matte" / f"{f:05d}.png")
                if f in cut:
                    out = rgb.convert("RGBA")
                    out.putalpha(alpha)
                    out.save(work / "cut" / f"{f:05d}.png")
    return {"frames": n, "cut_frames": sorted(cut), "matte_frames": sorted(matte)}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: prep.py projects/<name>/reel.json")
    r = prep(sys.argv[1])
    print(json.dumps({"frames": r["frames"], "cut": len(r["cut_frames"]), "matte": len(r["matte_frames"])}))
