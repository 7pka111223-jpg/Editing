import re
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
REPO = SK.parents[2]
SKILL = (SK / "SKILL.md").read_text(encoding="utf-8")
DOCS = [SK / "SKILL.md"] + sorted(p for p in (SK / "references").glob("*.md") if not p.name.startswith("._"))
REFS = ["hooks", "formats", "captions", "rotoscoping", "motion-graphics", "muscles", "sfx", "music",
        "storyboard", "shooting", "qa", "tesseract"]


def test_frontmatter():
    head = SKILL.split("---")[1]
    assert "name: tob-reels" in head
    for w in ("TripleOneBars", "Jeff Nippard", "technique breakdown", "myth-busting", "quiz", "transformation",
              "level breakdown", "Ladies Only", "class announcement", "lead gen", "Egyptian Arabic",
              "muscle highlights"):
        assert w.lower() in head.lower(), w


def test_every_reference_exists_and_is_linked():
    for r in REFS:
        assert (SK / "references" / f"{r}.md").is_file(), r
        assert f"references/{r}.md" in SKILL, f"SKILL.md does not link references/{r}.md"
    linked = set(re.findall(r"\]\((references/[^)#]+)", SKILL))
    for link in linked:
        assert (SK / link).is_file(), link


def test_every_relative_link_resolves():
    for d in DOCS:
        for link in re.findall(r"\]\(([^)#\s]+)", d.read_text(encoding="utf-8")):
            if link.startswith(("http", "mailto")):
                continue
            assert (d.parent / link).resolve().exists(), f"{d.name}: broken link {link}"


def test_every_command_names_an_existing_script():
    seen = 0
    for d in DOCS:
        for m in re.finditer(r"(?<![\w/.-])((?:\.\./)*(?:scripts|engine)[/\\][\w.-]+\.(?:py|mjs))", d.read_text(encoding="utf-8")):
            rel = m.group(1).replace("\\", "/")
            seen += 1
            ok = (SK / rel).is_file() or (REPO / rel.lstrip("./")).is_file()
            assert ok, f"{d.name}: {rel} does not exist"
        for m in re.finditer(r"\$S/([\w.-]+\.py)", d.read_text(encoding="utf-8")):
            seen += 1
            assert (SK / "scripts" / m.group(1)).is_file(), f"{d.name}: $S/{m.group(1)} does not exist"
    assert seen >= 20


def test_skill_required_words():
    low = SKILL.lower()
    assert "ask" in low and "never guess" in low
    assert "whisper" in low and "only when the user asks" in low
    for w in ("@tripleonebars", "WARRIORS", "SPARTANS", "LEGENDS", "unproven on real TOB footage",
              "sfx_kit.py sync"):
        assert w in SKILL, w


def test_skill_steps_cover_the_flow():
    for s in ("validate.py", "storyboard.py shotlist", "captions.py", "prep.py", "muscles_track.py",
              "track_plane.py", "storyboard.py board", "deliver.py", "qa.py"):
        assert s in SKILL, s


def test_skill_is_short():
    assert len(SKILL.splitlines()) <= 200
