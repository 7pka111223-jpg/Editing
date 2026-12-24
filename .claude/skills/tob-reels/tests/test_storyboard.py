import json
import sys
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "scripts"))
import storyboard  # noqa: E402


def test_shotlist_clean_plate(tmp_path):
    p = storyboard.shotlist("technique-breakdown", name="tb", projects_root=tmp_path)
    assert p == tmp_path / "tb" / "shotlist.md"
    text = p.read_text(encoding="utf-8")
    assert "clean plate" in text.lower() and "3 s" in text
    assert "4K 30 fps" in text and "HDR off" in text and "AE/AF lock" in text
    assert "locked" in text and "gimbal-follow" in text


def test_shotlist_osmo_clap(tmp_path):
    text = storyboard.shotlist("athlete-interview", name="ai", projects_root=tmp_path).read_text(encoding="utf-8")
    assert "Osmo Nano" in text and "clap" in text.lower()


def fixture_reel(tmp_path):
    reel = {"name": "boardfix", "format": "technique-breakdown", "coach": "Bebo", "lang": "en", "duration": 2.0,
            "layers": [{"id": "ttl", "component": "title", "in": 0, "out": 1, "props": {"text": "PULL UP"}}],
            "muscles": [{"mode": "body", "muscle": "chest", "view": "front", "in": 1, "out": 2}],
            "sfx": [{"t": 0, "role": "impact"}, {"t": 1.1, "role": "pop"}],
            "claims": [{"text": "x", "author": "Schoenfeld", "year": 2017, "journal": "JSCR"}],
            "beats": [{"t": 0, "label": "Hook", "say": "Stop", "caption": "STOP DOING THIS", "components": ["ttl"], "hook": True},
                      {"t": 1, "label": "Chest", "say": "Feel it", "caption": "CHEST", "components": [], "hook": False, "claim": 0}]}
    p = tmp_path / "reel.json"
    p.write_text(json.dumps(reel), encoding="utf-8")
    return p


def test_board_stills(tmp_path, media_root):
    proj = tmp_path / "projects"
    out = storyboard.board(fixture_reel(tmp_path), projects_root=proj)
    d = media_root / "boardfix" / "storyboard"
    assert out == d / "index.html"
    assert len([p for p in d.glob("beat-*.png") if not p.name.startswith("._")]) == 2
    html = out.read_text(encoding="utf-8")
    assert "STOP DOING THIS" in html and "impact" in html and "Schoenfeld" in html
    assert "figure" in html and "no track file" in html
    md = (proj / "boardfix" / "board.md").read_text(encoding="utf-8")
    assert "no track file" in md and "title" in md


def test_storyboard_reads_reel_with_media_variable(tmp_path, monkeypatch):
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "m"))
    p = tmp_path / "reel.json"
    p.write_text(json.dumps({"source": {"video": "${TOB_MEDIA}/n/v.mp4"}}), encoding="utf-8")
    assert storyboard._read(p)["source"]["video"] == str(tmp_path / "m" / "n" / "v.mp4")
