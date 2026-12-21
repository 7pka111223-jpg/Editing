import json
import sys
from pathlib import Path

import pytest
from conftest import ff
from PIL import Image

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "scripts"))
sys.path.insert(0, str(SK / "engine"))
import deliver as deliver_mod  # noqa: E402
import qa as qamod  # noqa: E402


def _clip(tmp_path, name, fps, gain_db, size, color, dur):
    out = tmp_path / name
    ff(["-f", "lavfi", "-i", f"color=c={color}:s={size}:r={fps}:d={dur}",
        "-f", "lavfi", "-i", f"sine=f=220:d={dur}:r=48000", "-af", f"volume={gain_db}dB",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-r", fps, "-c:a", "aac", "-ar", "48000",
        "-b:a", "192k", "-movflags", "+faststart", out])
    return out


def clip(tmp_path, name, fps=30, lufs=-14.0, size="1080x1920", color="0x1A1A1A", dur=3):
    """Synthetic clip at ~lufs integrated (gain is linear, so one calibration pass is enough)."""
    l0, _ = qamod.loudness(_clip(tmp_path, "cal_" + name, fps, 0, size, color, dur))
    return _clip(tmp_path, name, fps, lufs - l0, size, color, dur)


def test_qa_detects_24fps(tmp_path):
    r = qamod.qa(clip(tmp_path, "a.mp4", fps=24))
    assert not r["pass"]
    assert not r["checks"]["fps"]["pass"]


def test_qa_detects_loud(tmp_path):
    r = qamod.qa(clip(tmp_path, "b.mp4", lufs=-8))
    assert not r["pass"]
    assert not r["checks"]["loudness"]["pass"]


def test_qa_pass(tmp_path):
    r = qamod.qa(clip(tmp_path, "c.mp4"))
    assert r["pass"], r["checks"]
    for k in ("contact_sheet", "safezone_sheet"):
        assert Path(r[k]).is_file()
        assert max(Image.open(r[k]).size) <= 1280
    assert Path(r["report"]).name == "c_qa.md"
    assert Path(r["report"]).is_file()


def test_qa_black_frame0_fails(tmp_path):
    r = qamod.qa(clip(tmp_path, "d.mp4", color="black"))
    assert not r["checks"]["frame0"]["pass"]


def test_qa_duration_vs_reel(tmp_path):
    p = clip(tmp_path, "e.mp4")
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps({"name": "e", "duration": 5.0, "layers": []}))
    r = qamod.qa(p, rj)
    assert not r["checks"]["duration"]["pass"]
    assert r["palette"]["off_palette_total"] == 0


def test_deliver_no_overwrite(tmp_path, media_root):
    src = clip(tmp_path, "src.mp4", dur=1)
    (tmp_path / "t.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nhello there\n", encoding="utf-8")
    reel = {"name": "dl", "format": "technique-breakdown", "lang": "en", "duration": 1.0, "coach": "Bebo",
            "source": {"video": str(src), "in": 0, "out": 1}, "layers": [],
            "transcript": {"file": str(tmp_path / "t.srt"), "kind": "srt"}}
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps(reel))
    work = media_root / "dl" / "work"
    (work / "plate").mkdir(parents=True)
    ff(["-i", src, "-start_number", "0", work / "plate" / "%05d.jpg"])
    (work / "captions.json").write_text("[]")
    a = deliver_mod.deliver(rj)
    b = deliver_mod.deliver(rj)
    assert a["reel"].name == "dl.mp4" and a["reel_no_music"].name == "dl_no-music.mp4"
    assert b["reel"].name == "dl_v2.mp4" and b["reel_no_music"].name == "dl_no-music_v2.mp4"
    assert a["reel"].is_file() and b["reel"].is_file()
    assert qamod.probe(b["reel"])["fps"] == 30


def test_deliver_refuses_invalid(tmp_path, media_root):
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps({"name": "bad", "intake": ["x"]}))
    with pytest.raises(SystemExit) as e:
        deliver_mod.deliver(rj)
    assert "intake" in str(e.value)


def test_deliver_names_missing_step(tmp_path, media_root):
    src = clip(tmp_path, "src.mp4", dur=1)
    reel = {"name": "dm", "format": "technique-breakdown", "lang": "en", "duration": 1.0, "coach": "Bebo",
            "source": {"video": str(src), "in": 0, "out": 1}, "layers": [],
            "transcript": {"file": str(src), "kind": "srt"}}
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps(reel))
    with pytest.raises(SystemExit) as e:
        deliver_mod.deliver(rj)
    assert "prep.py" in str(e.value) and "captions.py" in str(e.value)
