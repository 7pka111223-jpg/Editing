import json
import re
import sys
from pathlib import Path

import pytest

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "scripts"))
from validate import validate, COACHES  # noqa: E402

TEMPLATES = SK / "templates"
FORMATS = ["technique-breakdown", "myth-busting", "quiz", "transformation", "class-announcement",
           "athlete-interview", "science-fact", "level-breakdown", "ladies-only-promo", "lead-gen"]
COMPONENTS = {p.stem for p in (SK / "engine" / "components").glob("*.js") if not p.name.startswith("._")} | {"counter", "quiz"}
CLAIM = {"text": "Training close to failure builds muscle", "author": "Schoenfeld", "year": 2017,
         "journal": "J Strength Cond Res"}


def load(fmt):
    return json.loads((TEMPLATES / f"{fmt}.json").read_text(encoding="utf-8"))


VALUES = {"MONTHS": 6, "BEFORE_TIME": 0.5, "AFTER_TIME": 12.0, "REP_COUNT": 10, "MUSCLE": "chest", "VIEW": "front",
          "KEYWORD": "TESTKEY", "TIME_UNIT": "MONTHS"}
PH = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def fill(v):
    if isinstance(v, str):
        m = PH.fullmatch(v)
        if m and m.group(1) in VALUES:
            return VALUES[m.group(1)]
        return PH.sub(lambda m: str(VALUES.get(m.group(1), m.group(1).title().replace("_", " "))), v)
    if isinstance(v, dict):
        return {k: fill(x) for k, x in v.items()}
    if isinstance(v, list):
        return [fill(x) for x in v]
    return v


def filled(fmt, coach=None):
    """The template with the intake answers a coach would give (every placeholder filled, intake consumed)."""
    r = fill(load(fmt))
    del r["intake"]
    r["coach"] = coach or ("Farah" if fmt == "ladies-only-promo" else "Bebo")
    r["transcript"] = {"file": "t.srt", "kind": "srt"}
    if fmt in ("science-fact", "myth-busting"):
        r["claims"] = [dict(CLAIM)]
    return r


@pytest.mark.parametrize("fmt", FORMATS)
def test_template_validates_once_filled(fmt):
    assert validate(filled(fmt)) == []


@pytest.mark.parametrize("fmt", FORMATS)
def test_unfilled_template_fails_naming_placeholders(fmt):
    r = load(fmt)
    r["coach"] = "Bebo"
    r["transcript"] = {"file": "t.srt", "kind": "srt"}
    if fmt in ("science-fact", "myth-busting"):
        r["claims"] = [dict(CLAIM)]
    errs = validate(r)
    text = "\n".join(errs)
    assert "template 'intake' list" in text
    for ph in set(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps({k: v for k, v in r.items() if k != "intake"}))):
        assert f"Unfilled placeholder {ph} at" in text, ph


@pytest.mark.parametrize("fmt", FORMATS)
def test_every_placeholder_has_an_intake_question(fmt):
    r = load(fmt)
    asked = {f for q in r["intake"] for f in q.get("fills", [])}
    used = set(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps({k: v for k, v in r.items() if k != "intake"})))
    assert used <= asked, used - asked


def test_female_coach_technique_breakdown_needs_figure():
    errs = validate(filled("technique-breakdown", coach="Farah"))
    assert any("anatomy figure" in e for e in errs)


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
