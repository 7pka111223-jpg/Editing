import json
import sys
from pathlib import Path

import numpy as np

from audio_util import SR, ffmpeg, loudness, read_f32, tone_amp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import mix as mixmod  # noqa: E402


def _reel(tmp_path, with_music=True, voice_for=2.0, total=4.0):
    # voice: 440 Hz for the first `voice_for` seconds then silence; music: 1000 Hz, looped to the duration
    src = tmp_path / "v.mp4"
    ffmpeg(["-f", "lavfi", "-i", f"color=c=black:s=64x64:r=30:d={total}",
            "-f", "lavfi", "-i", f"sine=f=440:d={total}:r=48000",
            "-af", f"volume=0.3,volume=enable='gt(t,{voice_for})':volume=0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", src])
    music = tmp_path / "m.wav"
    ffmpeg(["-f", "lavfi", "-i", "sine=f=1000:d=1.5:r=48000", "-af", "volume=0.5", music])
    reel = {"name": "t", "duration": total, "source": {"video": str(src), "in": 0, "out": total},
            "sfx": [], "music": {"file": str(music) if with_music else None, "under_voice_db": -18}}
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps(reel))
    return rj


def test_mix_loudness(tmp_path, media_root):
    out = mixmod.mix(_reel(tmp_path))
    for k in ("with_music", "no_music"):
        i, tp = loudness(out[k])
        print(k, i, tp)
        assert abs(i - -14) <= 0.5, (k, i)
        assert tp <= -1.0, (k, tp)


def test_mix_ducking(tmp_path, media_root):
    out = mixmod.mix(_reel(tmp_path))
    y = read_f32(out["with_music"])
    during = y[int(0.5 * SR):int(1.9 * SR)]
    gap = y[int(2.5 * SR):int(3.9 * SR)]
    v = tone_amp(during, 440)
    m = tone_amp(during, 1000)
    assert 20 * np.log10(v / m) >= 15, (v, m)
    assert tone_amp(gap, 1000) > 0.003  # music is back in the gaps


def test_no_music_both_masters(tmp_path, media_root):
    out = mixmod.mix(_reel(tmp_path, with_music=False))
    assert out["with_music"].exists() and out["no_music"].exists()
    assert tone_amp(read_f32(out["with_music"])[SR:2 * SR], 1000) < 1e-3


def test_sfx_bus_many_cues(tmp_path):
    # regression: stream/label indices must count inputs, not argv items (3+ cues broke the filtergraph)
    ffmpeg(["-f", "lavfi", "-i", "sine=f=800:d=0.2:r=48000", tmp_path / "a.wav"])
    by_role = {"pop": [{"file": "a.wav", "peak_db": -6.0, "onset_ms": 0}]}
    out = mixmod._sfx_bus([(0.5, "pop"), (1.0, "pop"), (1.5, "pop"), (2.0, "pop")], 3.0, tmp_path, tmp_path, by_role)
    y = read_f32(out)
    assert tone_amp(y[int(1.0 * SR):int(1.2 * SR)], 800) > 0.01
