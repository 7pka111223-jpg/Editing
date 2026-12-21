import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

SK = Path(__file__).resolve().parents[1]
ENGINE = SK / "engine"
sys.path.insert(0, str(SK / "scripts"))
sys.path.insert(0, str(ENGINE))
from build import build  # noqa: E402
from captions import NeedsInput, build_captions, align_text_to_words  # noqa: E402
from palette import assert_tob_palette  # noqa: E402


def srt(tmp_path, text, start="00:00:00,000", end="00:00:04,800"):
    p = tmp_path / "a.srt"
    p.write_text(f"1\n{start} --> {end}\n{text}\n", encoding="utf-8")
    return p


def test_group_phrases(tmp_path):
    words = " ".join(f"w{i}" for i in range(12))
    caps = build_captions(srt(tmp_path, words), "srt", None)
    assert [len(c["tokens"]) for c in caps] == [4, 4, 4]
    assert caps[0]["tin"] == pytest.approx(0.0) and caps[-1]["tout"] == pytest.approx(4.8)
    for a, b in zip(caps, caps[1:]):
        assert a["tin"] < a["tout"] <= b["tin"] + 1e-9


def test_lang_tagging(tmp_path):
    caps = build_captions(srt(tmp_path, "السكوات 3 sets"), "srt", None)
    assert [t["lang"] for t in caps[0]["tokens"]] == ["ar", "num", "en"]
    assert [t["text"] for t in caps[0]["tokens"]] == ["السكوات", "3", "sets"]


def test_keyword_marker(tmp_path):
    caps = build_captions(srt(tmp_path, "do *squats* now"), "srt", None)
    assert caps[0]["keyword"] == 1 and caps[0]["tokens"][1]["text"] == "squats"
    caps = build_captions(srt(tmp_path, "*do* *squats* now"), "srt", None)
    assert caps[0]["keyword"] == 0 and all("*" not in t["text"] for t in caps[0]["tokens"])


def test_words_json(tmp_path):
    p = tmp_path / "w.json"
    p.write_text(json.dumps({"words": [{"word": "ركز", "start": 0, "end": .5}, {"word": "3", "start": .5, "end": .8},
                                        {"word": "sets", "start": .8, "end": 1.2}]}), encoding="utf-8")
    caps = build_captions(p, "words", None)
    assert caps[0]["tin"] == 0 and caps[0]["tout"] == pytest.approx(1.2) and len(caps[0]["tokens"]) == 3


def test_text_requires_consent(tmp_path):
    t = tmp_path / "t.txt"
    t.write_text("hello world", encoding="utf-8")
    with pytest.raises(NeedsInput, match="send an SRT with timings, or allow Whisper large-v3"):
        build_captions(t, "text", tmp_path / "a.wav")


def test_align_text_to_words():
    words = [{"word": "a", "start": 0, "end": 1}, {"word": "b", "start": 1, "end": 2}, {"word": "c", "start": 2, "end": 3}]
    caps = align_text_to_words("x y z", words)
    assert [t["text"] for c in caps for t in c["tokens"]] == ["x", "y", "z"]
    assert caps[0]["tin"] == 0 and caps[-1]["tout"] == 3


def make(tmp_path, items, layers=(), name="t"):
    work = tmp_path / "media" / name / "work"
    work.mkdir(parents=True, exist_ok=True)
    (work / "captions.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    reel = {"name": name, "fps": 30, "size": [1080, 1920], "duration": 4.0, "layers": list(layers)}
    rj = tmp_path / "reel.json"
    rj.write_text(json.dumps(reel))
    html = build(rj, tmp_path / "out")
    # test-only component so a layer can be active
    html.write_text(html.read_text(encoding="utf-8").replace(
        "TOB.init(window.REEL_DATA", "TOB.register('noop',()=>()=>{});TOB.init(window.REEL_DATA", 1), encoding="utf-8")
    return html


def still(html, out, t):
    r = subprocess.run(["node", str(ENGINE / "render.mjs"), str(html), str(out), "--still", str(t)],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr + r.stdout
    return np.asarray(Image.open(out).convert("RGB")).astype(int)


def bbox(a):
    m = np.abs(a - [10, 10, 10]).sum(axis=-1) > 12
    ys, xs = np.where(m)
    return (xs.min(), xs.max(), ys.min(), ys.max()) if len(ys) else None


MIXED = [{"tin": 0.0, "tout": 3.0, "keyword": None,
          "tokens": [{"text": "السكوات", "lang": "ar"}, {"text": "3", "lang": "num"}, {"text": "sets", "lang": "en"}]}]


def test_render_mixed_rtl(tmp_path, media_root, monkeypatch):
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "media"))
    html = make(tmp_path, MIXED)
    keep = Path(tempfile.gettempdir()) / "tob-captions-mixed-rtl.png"
    a = still(html, keep, 1.0)
    print("mixed RTL still:", keep)
    x0, x1, y0, y1 = bbox(a)
    assert y0 >= 1250 and y1 <= 1450, (y0, y1)
    assert x0 >= 60 and x1 <= 940
    assert_tob_palette(keep)
    # reading order: SETS (en) is left of the Arabic word, which sits rightmost
    cols = (np.abs(a - [10, 10, 10]).sum(axis=-1) > 12)[1250:1451].any(axis=0)
    xs = np.where(cols)[0]
    gaps = np.where(np.diff(xs) > 10)[0]
    assert len(gaps) >= 2, "expected three separated groups (SETS, 3, Arabic)"
    groups = np.split(xs, gaps + 1)
    assert groups[0].min() == x0 and groups[-1].max() == x1  # three+ separated groups, SETS leftmost


def test_caption_clamped(tmp_path, media_root, monkeypatch):
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "media"))
    lay = [{"id": "n", "component": "noop", "in": 0.5, "out": 3.5, "caption_y": 1700}]
    html = make(tmp_path, MIXED, lay)
    a = still(html, tmp_path / "c.png", 1.5)
    x0, x1, y0, y1 = bbox(a)
    assert y1 <= 1500 and y1 > 1450
    lay[0]["caption_y"] = 20
    a = still(make(tmp_path, MIXED, lay), tmp_path / "d.png", 1.5)
    assert bbox(a)[2] >= 210


def test_hidden_when_holds_screen(tmp_path, media_root, monkeypatch):
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "media"))
    lay = [{"id": "n", "component": "noop", "in": 0.5, "out": 3.5, "holds_screen": True}]
    a = still(make(tmp_path, MIXED, lay), tmp_path / "h.png", 1.5)
    assert bbox(a) is None


def test_caption_after_pause_clamped(tmp_path, media_root, monkeypatch):
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "media"))
    caps = [dict(MIXED[0], tin=1.0, tout=3.0)]
    lay = [{"id": "n", "component": "noop", "in": 0.5, "out": 3.5, "caption_y": 1700}]
    a = still(make(tmp_path, caps, lay), tmp_path / "p.png", 1.2)
    x0, x1, y0, y1 = bbox(a)
    assert 1450 < y1 <= 1500


def test_long_phrase_fits_safe_width(tmp_path, media_root, monkeypatch):
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "media"))
    toks = [{"text": w, "lang": "ar"} for w in ["الاسكوات", "العميقة", "بتبني", "عضلات", "الرجلين"]]
    toks[2:2] = [{"text": "3", "lang": "num"}, {"text": "REPS", "lang": "en"}]
    caps = [{"tin": 1.0, "tout": 3.0, "keyword": 1, "tokens": toks}]
    a = still(make(tmp_path, caps), tmp_path / "l.png", 1.5)
    x0, x1, y0, y1 = bbox(a)
    assert x0 >= 60 and x1 <= 940, (x0, x1)
    assert y1 <= 1450


def test_consecutive_english_tokens_keep_order(tmp_path, media_root, monkeypatch):
    # regression: two English tokens in an RTL caption were isolated separately and displayed reversed
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "media"))
    ar = {"text": "\u0623\u0643\u0628\u0631", "lang": "ar"}
    split = [{"tin": 0.0, "tout": 3.0, "keyword": None, "tokens": [ar, {"text": "leg", "lang": "en"}, {"text": "extension", "lang": "en"}]}]
    one = [{"tin": 0.0, "tout": 3.0, "keyword": None, "tokens": [ar, {"text": "leg extension", "lang": "en"}]}]
    a = still(make(tmp_path, split), tmp_path / "a.png", 1.0)
    b = still(make(tmp_path, one), tmp_path / "b.png", 1.0)
    assert np.array_equal(a, b)
