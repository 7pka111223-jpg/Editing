import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "scripts"))
sys.path.insert(0, str(SK / "engine"))
from prep import prep  # noqa: E402


def write_reel(tmp_path, src, **extra):
    reel = {"name": "t", "fps": 30, "size": [1080, 1920], "source": {"video": str(src)}}
    reel.update(extra)
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps(reel))
    return rj


def disc_matte(rgb):
    a = np.asarray(rgb).astype(int)
    return Image.fromarray(((a[..., 1] > 90) & (a[..., 0] < 80) & (a[..., 2] < 80)).astype(np.uint8) * 255)


def work(media_root):
    return media_root / "t" / "work"


def nums(d):
    return sorted(int(p.stem) for p in d.glob("*.*"))


def test_prep_frame_count_vfr(tmp_path, media_root, vfr_clip):
    rj = write_reel(tmp_path, vfr_clip, duration=3.0)
    r = prep(rj)
    assert r["frames"] == 90
    assert nums(work(media_root) / "plate") == list(range(90))
    assert Image.open(work(media_root) / "plate" / "00000.jpg").size == (1080, 1920)


def test_prep_frame_count_defaults_to_probe(tmp_path, media_root, synthetic_clip):
    rj = write_reel(tmp_path, synthetic_clip)
    assert prep(rj)["frames"] == 90


def test_prep_cutout_only_ranges(tmp_path, media_root, synthetic_clip):
    rj = write_reel(tmp_path, synthetic_clip, duration=3.0, plate={"cutout_ranges": [[0.5, 1.0], [2.0, 2.2]]})
    r = prep(rj, matte_fn=disc_matte)
    want = list(range(15, 30)) + list(range(60, 66))
    assert r["cut_frames"] == want
    assert nums(work(media_root) / "cut") == want
    im = Image.open(work(media_root) / "cut" / "00015.png")
    assert im.mode == "RGBA" and np.asarray(im)[..., 3].max() == 255


def test_prep_body_muscle_gets_matte_without_cutout(tmp_path, media_root, synthetic_clip):
    rj = write_reel(tmp_path, synthetic_clip, duration=3.0,
                    muscles=[{"mode": "body", "muscle": "quads", "in": 1.0, "out": 1.5},
                             {"mode": "figure", "muscle": "lats", "in": 2.0, "out": 2.5}])
    r = prep(rj, matte_fn=disc_matte)
    assert r["cut_frames"] == []
    assert nums(work(media_root) / "matte") == list(range(30, 45))
    assert not (work(media_root) / "cut").exists() or not nums(work(media_root) / "cut")


@pytest.mark.slow
def test_prep_real_matte_py(tmp_path, media_root, synthetic_clip):
    """Integration: really invokes scripts/matte.py (RVM) in the roto venv on a short range. RVM may find no person
    in the synthetic disc clip, so only the files/format are asserted. May be slow on first GPU load."""
    py = Path(__file__).resolve().parents[4] / "vendor" / ".venvs" / "roto" / "Scripts" / "python.exe"
    if not py.exists():
        pytest.skip("roto venv missing")
    rj = write_reel(tmp_path, synthetic_clip, duration=3.0, plate={"cutout_ranges": [[0.0, 0.2]]})
    r = prep(rj)
    assert r["cut_frames"] == list(range(6))
    assert nums(work(media_root) / "cut") == list(range(6))
    assert Image.open(work(media_root) / "cut" / "00000.png").mode == "RGBA"
    assert nums(work(media_root) / "matte") == list(range(6))
