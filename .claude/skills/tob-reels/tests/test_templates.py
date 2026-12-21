import json
import sys
from pathlib import Path

import pytest

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "scripts"))
from validate import validate, COACHES  # noqa: E402

TEMPLATES = SK / "templates"
FORMATS = ["technique-breakdown", "myth-busting", "quiz", "transformation", "class-announcement",
           "athlete-interview", "science-fact", "level-breakdown", "ladies-only-promo", "lead-gen"]
COMPONENTS = {p.stem for p in (SK / "engine" / "components").glob("*.js")} | {"counter", "quiz"}
CLAIM = {"text": "Training close to failure builds muscle", "author": "Schoenfeld", "year": 2017,
         "journal": "J Strength Cond Res"}


def load(fmt):
    return json.loads((TEMPLATES / f"{fmt}.json").read_text(encoding="utf-8"))


def filled(fmt):
    """The template with the intake answers a coach would give."""
    r = load(fmt)
    r["coach"] = "Farah" if fmt == "ladies-only-promo" else "Bebo"
    r["transcript"] = {"file": "t.srt", "kind": "srt"}
    if fmt in ("science-fact", "myth-busting"):
        r["claims"] = [dict(CLAIM)]
    return r


@pytest.mark.parametrize("fmt", FORMATS)
def test_template_validates_once_filled(fmt):
    assert validate(filled(fmt)) == []


@pytest.mark.parametrize("fmt", FORMATS)
def test_template_hook_at_zero(fmt):
    r = load(fmt)
    b0 = r["beats"][0]
    assert b0["hook"] is True and b0["t"] == 0 and b0["caption"]
    assert r["format"] == fmt and r["intake"]
    assert [b["t"] for b in r["beats"]] == sorted(b["t"] for b in r["beats"])


@pytest.mark.parametrize("fmt", FORMATS)
def test_template_components_are_real(fmt):
    r = load(fmt)
    ids = {l["id"] for l in r["layers"]}
    for l in r["layers"]:
        assert l["component"] in COMPONENTS, l
        assert l["out"] <= r["duration"]
    for b in r["beats"]:
        assert set(b["components"]) <= ids, b


def test_ladies_only_uses_figure_only():
    r = load("ladies-only-promo")
    assert r["muscles"] and all(m["mode"] == "figure" for m in r["muscles"])
    assert r["cta"]["handle"] == "@tripleonebars"


@pytest.mark.parametrize("fmt", ["science-fact", "myth-busting"])
def test_science_intake_asks_claim_and_source(fmt):
    text = json.dumps(load(fmt)["intake"]).lower()
    assert "claim" in text and "source" in text


def test_level_breakdown_levels_english():
    r = load("level-breakdown")
    assert any(l["component"] == "level-ladder" for l in r["layers"])
