"""deliver(reel_json) -> {"reel": Path, "reel_no_music": Path}

Validates (R10: refuses on errors), renders the page (render.mjs --sub 4, lossless), muxes each mix.py master and
encodes to PLAYBOOK section 0 into TOB_MEDIA/<name>/out/. Never overwrites: appends _v2, _v3, ...
Needs the work files from earlier steps (plate frames: prep.py; captions.json: captions.py); fails naming the step.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
REPO = SK.parents[2]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(SK / "engine"))
sys.path.insert(0, str(SK / "scripts"))
from roto import ff_popen  # noqa: E402
from build import build  # noqa: E402
from tobenv import load_reel, media_root  # noqa: E402
import mix as mixmod  # noqa: E402
import validate as validatemod  # noqa: E402

ENCODE = ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "18", "-r", "30",
          "-fps_mode", "cfr", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
          "-movflags", "+faststart", "-c:a", "aac", "-ar", "48000", "-b:a", "192k"]


def _run(cmd):
    p = ff_popen([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = p.communicate()
    if p.returncode:
        raise RuntimeError(f"{Path(str(cmd[0])).name} failed ({p.returncode}): "
                           f"{(err or out).decode(errors='replace')[-2000:]}")


def _versioned(out_dir, stems):
    n = 1
    while any((out_dir / f"{s}{'' if n == 1 else f'_v{n}'}.mp4").exists() for s in stems):
        n += 1
    return "" if n == 1 else f"_v{n}"


def _check_work(reel, root):
    work = root / "work"
    missing = []
    if (reel.get("source") is not None or reel.get("plate") is not None) and not any((work / "plate").glob("*.jpg")):
        missing.append(f"no plate frames in {work / 'plate'}: run scripts/prep.py")
    if reel.get("transcript") and not (work / "captions.json").is_file():
        missing.append(f"no {work / 'captions.json'}: run scripts/captions.py")
    if missing:
        raise SystemExit("deliver: missing work files:\n- " + "\n- ".join(missing))


def deliver(reel_json):
    reel_json = Path(reel_json)
    reel = load_reel(reel_json)
    errs = validatemod.validate(reel)
    if errs:
        raise SystemExit("deliver: reel.json is not valid, fix these first:\n" + "\n".join(f"- {e}" for e in errs))
    name = reel.get("name", reel_json.parent.name)
    root = media_root() / name
    _check_work(reel, root)
    out_dir = root / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    dur = reel.get("duration") or (reel["source"]["out"] - reel["source"].get("in", 0))
    masters = mixmod.mix(reel_json)
    html = build(reel_json, root / "work" / "build")
    suffix = _versioned(out_dir, [name, f"{name}_no-music"])
    result = {}
    with tempfile.TemporaryDirectory() as td:
        video = Path(td) / "render.mp4"
        r = subprocess.run(["node", str(SK / "engine" / "render.mjs"), str(html), str(video), "--fps", "30",
                            "--sub", "4"], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("render failed: " + (r.stderr or r.stdout)[-2000:])
        for key, stem, wav in (("reel", name, masters["with_music"]),
                               ("reel_no_music", f"{name}_no-music", masters["no_music"])):
            out = out_dir / f"{stem}{suffix}.mp4"
            _run(["ffmpeg", "-y", "-hide_banner", "-v", "error", "-i", video, "-i", wav, "-map", "0:v:0",
                  "-map", "1:a:0", "-t", f"{dur:.4f}", *ENCODE, out])
            result[key] = out
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: deliver.py projects/<name>/reel.json")
    for k, v in deliver(sys.argv[1]).items():
        print(f"{k}: {v}")
