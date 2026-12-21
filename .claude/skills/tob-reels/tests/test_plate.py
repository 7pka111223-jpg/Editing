import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SK = Path(__file__).resolve().parents[1]
ENGINE = SK / "engine"
sys.path.insert(0, str(SK / "scripts"))
sys.path.insert(0, str(ENGINE))
from build import build  # noqa: E402
from prep import prep  # noqa: E402
from palette import assert_tob_palette  # noqa: E402
from test_prep import disc_matte  # noqa: E402


def setup(tmp_path, clip, **extra):
    reel = {"name": "t", "fps": 30, "size": [1080, 1920], "duration": 3.0, "source": {"video": str(clip)}, "layers": []}
    reel.update(extra)
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps(reel))
    prep(rj, matte_fn=disc_matte)
    return build(rj, tmp_path / "out")


def still(html, out, t):
    r = subprocess.run(["node", str(ENGINE / "render.mjs"), str(html), str(out), "--still", str(t)],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr + r.stdout
    return np.asarray(Image.open(out).convert("RGB")).astype(int)


def disc_bbox(a):
    m = (a[..., 1] > 90) & (a[..., 0] < 80) & (a[..., 2] < 80)  # fixture disc renders green
    ys, xs = np.where(m)
    return xs.min(), xs.max(), ys.min(), ys.max()


def test_plate_camera_scale(tmp_path, media_root, synthetic_clip):
    t = 0.5  # disc is a 200 px circle here
    base = still(setup(tmp_path, synthetic_clip), tmp_path / "a.png", t)
    x0, x1, y0, y1 = disc_bbox(base)
    cx, cy = (x0 + x1) / 2 / 1080, (y0 + y1) / 2 / 1920
    html = setup(tmp_path, synthetic_clip, camera=[{"t": 0, "scale": 1.35, "cx": cx, "cy": cy, "move": "cut"}])
    z = still(html, tmp_path / "b.png", t)
    z0, z1, w0, w1 = disc_bbox(z)
    assert abs((z1 - z0 + 1) / (x1 - x0 + 1) - 1.35) < 0.04
    assert abs((w1 - w0 + 1) / (y1 - y0 + 1) - 1.35) < 0.04


def test_effect_tint_red(tmp_path, media_root, synthetic_clip):
    t = 0.5
    html = setup(tmp_path, synthetic_clip, plate={"cutout_ranges": [[0, 3]]},
                 effects=[{"type": "tint", "color": "red", "in": 0, "out": 3}])
    a = still(html, tmp_path / "t.png", t)
    ref = still(setup(tmp_path, synthetic_clip), tmp_path / "r.png", t)
    x0, x1, y0, y1 = disc_bbox(ref)
    px = a[(y0 + y1) // 2, (x0 + x1) // 2]
    assert px[0] > 25 and px[1] < 30 and px[0] > 4 * max(px[1], px[2], 1), px
    assert not np.array_equal(px, ref[(y0 + y1) // 2, (x0 + x1) // 2])
    im = Image.open(tmp_path / "t.png").convert("RGB")
    im.paste((10, 10, 10), (int(x0) - 40, int(y0) - 40, int(x1) + 40, int(y1) + 40))
    im.save(tmp_path / "t2.png")
    assert_tob_palette(tmp_path / "t2.png", tolerance=40)


def test_effect_outline_and_flash(tmp_path, media_root, synthetic_clip):
    html = setup(tmp_path, synthetic_clip, plate={"cutout_ranges": [[0, 3]]},
                 effects=[{"type": "outline", "color": "chalk", "in": 0, "out": 3, "width": 8},
                          {"type": "flash", "in": 1.5, "out": 1.8}])
    o = still(html, tmp_path / "o.png", 0.5)
    f = still(html, tmp_path / "f.png", 1.5)
    ref = still(setup(tmp_path, synthetic_clip), tmp_path / "r.png", 0.5)
    chalk = (np.abs(o - [244, 244, 244]).sum(axis=-1) < 30) & ~(np.abs(ref - [244, 244, 244]).sum(axis=-1) < 30)
    assert chalk.sum() > 500
    assert f.min() > 240
