import json
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import ff  # noqa: F401

SK = Path(__file__).resolve().parents[1]
ENGINE = SK / "engine"
sys.path.insert(0, str(ENGINE))
from build import build  # noqa: E402
from PIL import Image  # noqa: E402


def make(tmp_path, duration=2.0, **extra):
    reel = {"name": "t", "format": "technique-breakdown", "fps": 30, "size": [1080, 1920],
            "duration": duration, "layers": []}
    reel.update(extra)
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps(reel))
    return build(rj, tmp_path / "out")


def render(html, out, *args):
    return subprocess.run(["node", str(ENGINE / "render.mjs"), str(html), str(out), *args],
                          capture_output=True, text=True, timeout=300)


def test_render_still_onyx(tmp_path, media_root):
    html = make(tmp_path)
    out = tmp_path / "s.png"
    r = render(html, out, "--still", "0.5")
    assert r.returncode == 0, r.stderr + r.stdout
    im = Image.open(out).convert("RGB")
    assert im.size == (1080, 1920)
    assert im.getpixel((540, 960)) == (10, 10, 10)


def probe(path, entry):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                        "-show_entries", f"stream={entry}", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return r.stdout.strip()


def test_render_frame_count(tmp_path, media_root):
    html = make(tmp_path)
    out = tmp_path / "o.mp4"
    r = render(html, out)
    assert r.returncode == 0, r.stderr + r.stdout
    assert probe(out, "nb_read_frames") == "60"


def test_render_alpha(tmp_path, media_root):
    html = make(tmp_path, duration=0.5)
    out = tmp_path / "o.mov"
    r = render(html, out, "--alpha")
    assert r.returncode == 0, r.stderr + r.stdout
    assert "yuva" in probe(out, "pix_fmt")


def test_render_fails_on_component_throw(tmp_path, media_root):
    html = make(tmp_path, duration=0.5,
                layers=[{"id": "x", "component": "nope", "depth": "front", "in": 0, "out": 1, "props": {}}])
    r = render(html, tmp_path / "o.png", "--still", "0.2")
    assert r.returncode != 0


def test_render_frame_count_sub4(tmp_path, media_root):
    html = make(tmp_path, duration=1.0)
    out = tmp_path / "o.mp4"
    r = render(html, out, "--sub", "4")
    assert r.returncode == 0, r.stderr + r.stdout
    assert probe(out, "nb_read_frames") == "30"
