import copy
import subprocess
import sys
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "scripts"))
from validate import validate  # noqa: E402

GOOD = {
    "name": "t", "format": "technique-breakdown", "coach": "Bebo", "lang": "ar", "fps": 30,
    "size": [1080, 1920], "duration": 10,
    "transcript": {"file": "x.srt", "kind": "srt"},
    "layers": [], "cta": {"keyword": "LEGENDS", "handle": "@tripleonebars"},
}


def test_good_reel_valid():
    assert validate(GOOD) == []


def test_validate_requires_intake():
    r = {"name": "t", "format": "science-fact", "fps": 30, "size": [1080, 1920], "duration": 5,
         "claims": [{"text": "x", "author": "A", "journal": "J"}]}
    msgs = validate(r)
    assert len(msgs) == 3, msgs
    j = " | ".join(msgs)
    assert "transcript" in j and "coach" in j and "year" in j


def test_validate_female_on_body():
    r = copy.deepcopy(GOOD)
    r["coach"] = "Farah"
    r["muscles"] = [{"mode": "body", "muscle": "lats", "in": 1, "out": 2}]
    assert any("anatomy figure" in m for m in validate(r))
    r = copy.deepcopy(GOOD)
    r["format"] = "ladies-only-promo"
    r["muscles"] = [{"mode": "body", "muscle": "lats", "in": 1, "out": 2}]
    assert any("anatomy figure" in m for m in validate(r))


def test_validate_levels_and_handle():
    r = copy.deepcopy(GOOD)
    r["layers"] = [{"id": "l", "component": "level-ladder", "in": 0, "out": 2, "props": {"highlight": "Warrior"}}]
    assert any("WARRIORS" in m for m in validate(r))
    r["layers"][0]["props"]["highlight"] = "WARRIORS"
    assert validate(r) == []
    r["cta"]["handle"] = "@other"
    assert any("@tripleonebars" in m for m in validate(r))


def test_claims_required_for_science():
    r = copy.deepcopy(GOOD)
    r["format"] = "myth-busting"
    assert any("claims" in m for m in validate(r))


def test_cli_exit_code(tmp_path):
    p = tmp_path / "reel.json"
    p.write_text('{"name":"x"}')
    r = subprocess.run([sys.executable, str(SK / "scripts" / "validate.py"), str(p)], capture_output=True, text=True)
    assert r.returncode == 1 and r.stdout.strip()


def test_validate_file_expands_media_variable(tmp_path, monkeypatch):
    import json
    from validate import validate_file
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "m"))
    r = copy.deepcopy(GOOD)
    r["source"] = {"video": "${TOB_MEDIA}/t/v.mp4"}
    p = tmp_path / "reel.json"
    p.write_text(json.dumps(r), encoding="utf-8")
    assert validate_file(p) == []


import pytest  # noqa: E402


@pytest.mark.parametrize("key,val", [
    ("coach", ["Bebo"]), ("claims", "x"), ("claims", [5]), ("claims", {"a": 1}), ("layers", "x"), ("layers", {"a": 1}),
    ("muscles", "x"), ("muscles", [7]), ("muscles", {"a": 1}), ("cta", ["x"]), ("cta", {"keyword": 5}),
    ("format", ["science-fact"]), ("transcript", 5),
])
def test_malformed_input_reports_instead_of_crashing(key, val):
    r = copy.deepcopy(GOOD)
    r[key] = val
    out = validate(r)
    assert out and all(isinstance(m, str) for m in out)


def test_non_dict_reel_reports():
    assert validate([1, 2]) and validate("x")
