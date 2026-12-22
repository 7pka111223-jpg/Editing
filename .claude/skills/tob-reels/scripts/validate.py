"""Validate a reel.json. validate(reel) -> list of user-facing questions/errors (empty = valid)."""
import json
import re
import sys
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SK / "engine"))
from tobenv import load_reel  # noqa: E402
SCHEMA = json.loads((SK / "schema" / "reel.schema.json").read_text(encoding="utf-8"))
COACHES = {c["name"]: c for c in json.loads((SK / "assets" / "coaches.json").read_text(encoding="utf-8"))}
_MUSCLES = json.loads((SK / "assets" / "muscles.json").read_text(encoding="utf-8"))
MUSCLE_IDS = {m["id"] for m in _MUSCLES}
MUSCLE_BODY = {m["id"]: m.get("body_template") for m in _MUSCLES}
BODY_TEMPLATES = {k for k in json.loads((SK / "assets" / "body_templates.json").read_text(encoding="utf-8"))
                  if not k.startswith("_")}
LEVELS = ("WARRIORS", "SPARTANS", "LEGENDS")
LEVEL_RE = re.compile(r"warrior|spartan|legend", re.I)
HANDLE = "@tripleonebars"


def _level_ok(s):
    return not LEVEL_RE.search(s) or s in LEVELS


PLACEHOLDER_RE = re.compile(r"\{\{[A-Za-z0-9_ ]+\}\}")


def _paths(v, p=""):
    if isinstance(v, str):
        yield p, v
    elif isinstance(v, dict):
        for k, x in v.items():
            yield from _paths(x, f"{p}/{k}" if p else str(k))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from _paths(x, f"{p}/{i}" if p else str(i))


def _strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for x in v.values():
            yield from _strings(x)
    elif isinstance(v, list):
        for x in v:
            yield from _strings(x)


def validate(reel):
    from jsonschema import Draft7Validator
    errs = []
    for e in sorted(Draft7Validator(SCHEMA).iter_errors(reel), key=lambda e: list(map(str, e.path))):
        where = "/".join(map(str, e.path)) or "reel"
        errs.append(f"Schema: {where}: {e.message}")
    if errs or not isinstance(reel, dict):
        return errs

    if "intake" in reel:
        errs.append("reel.json still has the template 'intake' list: ask the user every intake question, fill the answers in, then delete 'intake'.")
    for path, s in _paths(reel):
        if path.startswith("intake"):
            continue
        for ph in dict.fromkeys(PLACEHOLDER_RE.findall(s)):
            errs.append(f"Unfilled placeholder {ph} at {path}: ask the user for this value and replace it (the template's intake lists the question).")

    if not reel.get("transcript"):
        errs.append("Missing transcript: which transcript file (SRT/VTT/text) should I use, or should I run Whisper large-v3?")
    coach = reel.get("coach")
    if not coach:
        errs.append("Missing coach: which coach is in this reel (Bebo, Sameh, Farah, Rowaida, Donia)?")
    elif coach not in COACHES:
        errs.append(f"Unknown coach '{coach}': expected one of {', '.join(COACHES)}.")
    for i, c in enumerate(reel.get("claims") or []):
        for k in ("author", "year", "journal"):
            if not (c or {}).get(k):
                errs.append(f"Claim {i + 1} is missing {k}: science claims need author, year and journal before rendering.")
    if reel.get("format") in ("science-fact", "myth-busting") and not reel.get("claims"):
        errs.append(f"Missing claims: format '{reel['format']}' needs at least one claim with author, year and journal.")

    female = coach in COACHES and not COACHES[coach]["on_body"]
    ladies = reel.get("format") == "ladies-only-promo"
    for m in reel.get("muscles") or []:
        if isinstance(m, dict) and m.get("mode") == "body" and (female or ladies):
            why = "format ladies-only-promo" if ladies else f"coach {coach}"
            errs.append(f"On-body muscle '{m.get('muscle')}' at {m.get('in')}s is not allowed for {why}: use the anatomy figure (mode 'figure') instead.")

    for m in reel.get("muscles") or []:
        if isinstance(m, dict) and m.get("mode") == "body" and m.get("muscle") in MUSCLE_IDS \
                and MUSCLE_BODY.get(m["muscle"]) not in BODY_TEMPLATES:
            errs.append(f"Muscle '{m['muscle']}' at {m.get('in')}s has no on-body template: use mode 'figure' "
                        f"(on-body templates: {', '.join(sorted(BODY_TEMPLATES))}).")

    def check_muscle(mid, where):
        if isinstance(mid, str) and mid not in MUSCLE_IDS:
            errs.append(f"Unknown muscle '{mid}' in {where}: expected one of {', '.join(sorted(MUSCLE_IDS))}.")
    for i, m in enumerate(reel.get("muscles") or []):
        if isinstance(m, dict):
            check_muscle(m.get("muscle"), f"muscles[{i}]")
    for l in reel.get("layers") or []:
        if isinstance(l, dict) and l.get("component") == "anatomy":
            pr = l.get("props") or {}
            check_muscle(pr.get("muscle"), f"layer '{l.get('id')}'")
            for a in pr.get("assist") or []:
                check_muscle(a, f"layer '{l.get('id')}' assist")
        if isinstance(l, dict) and l.get("component") in ("level-ladder", "badge"):
            for s in _strings(l.get("props") or {}):
                if not _level_ok(s):
                    errs.append(f"Layer '{l.get('id')}': level '{s}' must be exactly WARRIORS, SPARTANS or LEGENDS (English, uppercase).")
    cta = reel.get("cta") or {}
    if isinstance(cta, dict):
        if "handle" in cta and cta["handle"] != HANDLE:
            errs.append(f"cta.handle must be exactly {HANDLE}.")
        if isinstance(cta.get("keyword"), str) and not _level_ok(cta["keyword"]):
            errs.append(f"cta.keyword '{cta['keyword']}' must be exactly WARRIORS, SPARTANS or LEGENDS when it names a level.")
    return errs


def validate_file(path):
    """Validate a reel.json on disk, with ${TOB_MEDIA} and ~ media paths expanded like every other script does."""
    return validate(load_reel(path))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: validate.py projects/<name>/reel.json")
    out = validate_file(sys.argv[1])
    for m in out:
        print("-", m)
    sys.exit(1 if out else 0)
