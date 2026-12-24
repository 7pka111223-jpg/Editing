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
from prep import has_zscale, prep  # noqa: E402
import tobenv  # noqa: E402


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
    return sorted(int(p.stem) for p in d.glob("*.*") if p.stem.isdigit())


def test_has_zscale_parses_filter_listing():
    with_z = (" .. scale             V->V       Scale the input video size.\n"
              " .S zscale            V->V       Apply resizing, colorspace and bit depth conversion.\n")
    without_z = " .. scale             V->V       Scale the input video size.\n .. scale_vulkan      V->V       Scale\n"
    assert has_zscale(with_z)
    assert not has_zscale(without_z)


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
    py = Path(tobenv.roto_python(Path(__file__).resolve().parents[4]))
    if not py.exists():
        pytest.skip(f"roto venv missing ({py}); run scripts/install-ml.sh roto")
    rj = write_reel(tmp_path, synthetic_clip, duration=3.0, plate={"cutout_ranges": [[0.0, 0.2]]})
    r = prep(rj)
    assert r["cut_frames"] == list(range(6))
    assert nums(work(media_root) / "cut") == list(range(6))
    assert Image.open(work(media_root) / "cut" / "00000.png").mode == "RGBA"
    assert nums(work(media_root) / "matte") == list(range(6))


def _tagged_clip(tmp_path, color, vf, tags):
    from conftest import ff, VID
    out = tmp_path / "tagged.mp4"
    ff(["-f", "lavfi", "-i", f"color=c={color}:s=270x480:r=30:d=0.5", "-vf", vf, *VID, *tags, "-an", out])
    return out


def _centre(media_root, f=3):
    return np.asarray(Image.open(work(media_root) / "plate" / f"{f:05d}.jpg").convert("RGB")).astype(int)[240, 135]


def test_prep_vfr_probed_duration(tmp_path, media_root, vfr_clip):
    """No explicit duration: frames follow the true stream timeline (last pts + duration), here 2.4 s."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,duration_time",
                        "-of", "csv=p=0", str(vfr_clip)], capture_output=True, text=True)
    true = max(float(a) + float(b) for a, b in (ln.split(",")[:2] for ln in r.stdout.split() if "," in ln))
    n = prep(write_reel(tmp_path, vfr_clip))["frames"]
    assert n == round(true * 30) == 72


def test_prep_sdr_bt2020_matrix_to_bt709(tmp_path, media_root):
    """SDR clip encoded with the BT.2020 matrix must come out with the same RGB after conversion to BT.709."""
    clip = _tagged_clip(tmp_path, "0xE62828", "format=rgb24,scale=out_color_matrix=bt2020nc:out_range=tv,format=yuv420p",
                        ["-colorspace", "bt2020nc", "-color_primaries", "bt709", "-color_trc", "bt709"])
    prep(write_reel(tmp_path, clip, duration=0.5))
    px = _centre(media_root)
    assert np.abs(px - [0xE6, 0x28, 0x28]).max() <= 10, px


@pytest.mark.parametrize("trc", ["smpte2084", "arib-std-b67"])
def test_prep_hdr_tonemapped_to_sdr(tmp_path, media_root, trc):
    """PQ and HLG BT.2020 clips: exact frame count, SDR grey stays neutral and in a plausible range."""
    clip = _tagged_clip(tmp_path, "0x808080", "format=rgb24,scale=out_color_matrix=bt2020nc:out_range=tv,format=yuv420p",
                        ["-colorspace", "bt2020nc", "-color_primaries", "bt2020", "-color_trc", trc])
    r = prep(write_reel(tmp_path, clip, duration=0.5))
    assert r["frames"] == 15
    assert nums(work(media_root) / "plate") == list(range(15))
    px = _centre(media_root)
    assert 40 <= px.mean() <= 235 and px.max() - px.min() <= 8, px
