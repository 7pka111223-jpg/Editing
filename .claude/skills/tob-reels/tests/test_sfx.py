import json
import sys
from pathlib import Path

import numpy as np

from audio_util import SR, ffmpeg, read_f32, write_wav

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sfx_kit  # noqa: E402
import mix as mixmod  # noqa: E402


def _item(i, lic, dur=1000):
    return {"id": f"id{i}", "title": f"t{i}", "creator": "c", "license": lic, "license_version": "1.0",
            "license_url": f"https://creativecommons.org/x/{lic}", "url": f"https://x/{i}.mp3",
            "foreign_landing_url": f"https://freesound.org/{i}", "duration": dur, "filetype": "mp3"}


def test_license_filter():
    res = [_item(1, "cc0"), _item(2, "by"), _item(3, "by-nc"), _item(4, "by-sa"), _item(5, "by-nd"),
           _item(6, "pdm"), _item(7, "cc0", dur=5000), _item(8, "by-nc-sa")]
    kept = [i["id"] for i in sfx_kit.filter_items(res)]
    assert kept == ["id1", "id2"]


def test_search_uses_mocked_api_and_filters():
    calls = []

    def get_json(url):
        calls.append(url)
        return {"results": [_item(1, "by-nc"), _item(2, "by"), _item(3, "by-sa")]}

    out = sfx_kit.search("impact", get_json=get_json, delay=0)
    assert [i["id"] for i in out] == ["id2"]
    assert "license=cc0%2Cby" in calls[0] or "license=cc0,by" in calls[0]
    assert "source=freesound" in calls[0]


def test_onset_and_peak(tmp_path):
    x = np.zeros(SR // 2, dtype="<f4")
    x[SR // 10:SR // 10 + 100] = 0.5
    p = tmp_path / "a.wav"
    write_wav(p, x)
    a = sfx_kit.analyse(p)
    assert abs(a["onset_ms"] - 100) <= 2
    assert abs(a["peak_db"] - -6.0) < 0.2


def test_sfx_alignment(tmp_path, media_root):
    sfxdir = media_root / "sfx"
    sfxdir.mkdir()
    x = np.zeros(SR // 4, dtype="<f4")
    onset = int(0.040 * SR)
    x[onset:onset + 8] = 0.9
    write_wav(sfxdir / "click_1.wav", x)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps([{"role": "click", "id": "x", "license": "cc0", "creator": "c", "url": "u",
                                     "file": "click_1.wav", "peak_db": -0.9, "onset_ms": 40}]))
    src = tmp_path / "v.mp4"
    ffmpeg(["-f", "lavfi", "-i", "color=c=black:s=64x64:r=30:d=3", "-f", "lavfi", "-i", "sine=f=220:d=3:r=48000",
            "-af", "volume=0.02", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", src])
    reel = {"name": "t", "duration": 2.5, "source": {"video": str(src), "in": 0, "out": 2.5},
            "sfx": [{"t": 1.0, "role": "click"}], "music": {"file": None, "under_voice_db": -18}}
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps(reel))
    out = mixmod.mix(rj, manifest=manifest)
    y = read_f32(out["no_music"])
    peak_t = np.argmax(np.abs(y)) / SR
    assert abs(peak_t - 1.0) <= 0.010, peak_t
