import pytest
from PIL import Image, ImageDraw
from pathlib import Path
from palette import assert_tob_palette

FONTS = Path(__file__).resolve().parents[4] / "design" / "tripleonebars" / "fonts"


def test_fonts_exist():
    for n in ["BebasNeue.ttf", "Inter-Variable.ttf", "JetBrainsMono-Variable.ttf", "Cairo-Variable.ttf", "Cairo-Variable.woff2"]:
        assert (FONTS / n).exists(), n


def test_palette_rejects_green(tmp_path):
    p = tmp_path / "g.png"
    Image.new("RGB", (32, 32), (0, 255, 0)).save(p)
    with pytest.raises(AssertionError):
        assert_tob_palette(p)


def test_palette_accepts_red_glow(tmp_path):
    p = tmp_path / "r.png"
    im = Image.new("RGB", (101, 101), (10, 10, 10))
    px = im.load()
    for y in range(101):
        for x in range(101):
            t = max(0.0, 1 - (((x - 50) ** 2 + (y - 50) ** 2) ** 0.5) / 50)
            px[x, y] = tuple(round(a + (b - a) * t) for a, b in zip((10, 10, 10), (225, 6, 0)))
    im.save(p)
    assert_tob_palette(p)


def test_fixtures(synthetic_clip, vfr_clip, media_root):
    import os, subprocess, json
    assert os.environ["TOB_MEDIA"] == str(media_root)
    def pts(f):
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "json", str(f)], capture_output=True, text=True).stdout
        return [float(x["pts_time"]) for x in json.loads(o)["packets"]]
    assert len(pts(synthetic_clip)) == 90
    t = sorted(pts(vfr_clip))
    gaps = {round(b - a, 3) for a, b in zip(t, t[1:])}
    assert len(gaps) > 1
