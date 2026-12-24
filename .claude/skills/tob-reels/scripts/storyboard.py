"""storyboard.py shotlist <format> [--name N] | board <projects/<name>/reel.json>

shotlist: what the coach follows when filming (projects/<name>/shotlist.md).
board: one still per beat for the user to approve before rendering (TOB_MEDIA/<name>/storyboard/index.html,
board.md copied to projects/<name>/). The projects root is TOB_PROJECTS or <repo>/projects."""
import html
import json
import os
import subprocess
import sys
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
REPO = SK.parents[2]
sys.path.insert(0, str(SK / "engine"))
from build import build, media_root  # noqa: E402
from tobenv import load_reel  # noqa: E402

IPHONE = "iPhone 17: 4K 30 fps (never 24), HDR off, AE/AF lock (tap and hold), 1x lens, DJI Mic Mini 2 on the coach."


def _projects_root(root=None):
    return Path(root or os.environ.get("TOB_PROJECTS") or REPO / "projects")


def _read(p):
    data = json.loads(Path(p).read_text(encoding="utf-8-sig"))
    return load_reel(p) if isinstance(data, dict) else data


def shotlist(fmt, name=None, projects_root=None):
    tpl = SK / "templates" / f"{fmt}.json"
    if not tpl.is_file():
        raise SystemExit(f"unknown format '{fmt}': expected one of {', '.join(sorted(p.stem for p in tpl.parent.glob('*.json') if not p.name.startswith('._')))}")
    t = _read(tpl)
    name = name or fmt
    out = _projects_root(projects_root) / name / "shotlist.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    L = [f"# Shot list: {fmt} ({name})", "",
         "Location: CFC branch (or New Cairo). Say the lines in Egyptian Arabic; levels (WARRIORS, SPARTANS, LEGENDS) stay in English.", "",
         "## Phone settings", f"- {IPHONE}",
         "- Locked (tripod mode on the DJI gimbal) for every cut-out beat; gimbal-follow only for movement.",
         "- Coach off-centre on the left or right third; the other third stays empty for graphics. Head and feet clear of the top 210 px and bottom 420 px.",
         "- Osmo Nano (second angle, rare): clap once in view of both cameras to sync.", ""]
    n = 0
    for b in t["beats"]:
        n += 1
        L += [f"## {n}. {b['label']} ({b['t']:g} s)",
              f"- Phone: {b['camera']}",
              f"- Framing: coach on the {b['framing']} third",
              f"- Say: {b['say']}"]
        if b.get("hook"):
            L.append("- Hook: start talking and moving on frame 0, no greeting, no pause before the first word.")
        if b.get("cutout"):
            L.append("- Clean plate: after this take, record 3 s of empty background (nobody in frame), same phone position, locked.")
        L.append("- Osmo Nano angle: " + ("needed, clap to sync" if b.get("osmo") else "not needed"))
        L.append("")
    L += ["## Questions I will ask before editing"] + [f"- {q['ask']}" for q in t["intake"]]
    if t.get("note"):
        L += ["", f"Note: {t['note']}"]
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    return out


def _claim_src(reel, b):
    idx = b.get("claim")
    if idx is None:
        for l in reel.get("layers") or []:
            if l.get("id") in b.get("components", []) and l.get("component") == "evidence-card":
                idx = (l.get("props") or {}).get("claim_index")
    claims = reel.get("claims") or []
    if idx is None or idx >= len(claims):
        return ""
    c = claims[idx]
    return f"{c.get('author', '?')} {c.get('year', '?')}, {c.get('journal', '?')}"


def board(reel_json, projects_root=None):
    reel_json = Path(reel_json)
    reel = _read(reel_json)
    name = reel["name"]
    beats = reel.get("beats")
    if not beats:
        raise SystemExit("reel.json has no beats: copy them from templates/<format>.json first")
    d = media_root() / name / "storyboard"
    d.mkdir(parents=True, exist_ok=True)
    reel_html = build(reel_json, d / "build")
    fb_path = media_root() / name / "work" / "fallbacks.json"
    fallbacks = _read(fb_path) if fb_path.is_file() else []
    dur = reel.get("duration") or (beats[-1]["t"] + 2)
    comp_of = {l["id"]: l["component"] for l in reel.get("layers") or []}
    rows = []
    for i, b in enumerate(beats):
        end = beats[i + 1]["t"] if i + 1 < len(beats) else dur
        still_t = max(0.0, min(b["t"] + 0.5, end - 0.05, dur - 0.05))
        png = d / f"beat-{i:02d}.png"
        r = subprocess.run(["node", str(SK / "engine" / "render.mjs"), str(reel_html), str(png), "--still", f"{still_t:.2f}"],
                           capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            raise RuntimeError(f"beat {i} still failed: {r.stderr or r.stdout}")
        muscle = []
        for m in reel.get("muscles") or []:
            if m["in"] < end and m["out"] > b["t"]:
                fb = next((f for f in fallbacks if f["muscle"] == m["muscle"] and f["in"] == m["in"]), None)
                mode = "figure" if (m["mode"] == "figure" or fb) else "on-body"
                s = f"{m['muscle']}: {mode}"
                muscle.append(s + (f" (fallback: {fb['reason']})" if fb else ""))
        for l in reel.get("layers") or []:
            if l.get("component") == "anatomy" and l["id"] in b.get("components", []):
                muscle.append(f"{(l.get('props') or {}).get('muscle')}: figure")
        sfx = [s.get("role", "") + f" @{s['t']:g}s" for s in reel.get("sfx") or [] if b["t"] <= s["t"] < end]
        rows.append({"i": i, "png": png.name, "t": b["t"], "still_t": still_t, "label": b.get("label", ""), "hook": bool(b.get("hook")),
                     "caption": b.get("caption", ""), "say": b.get("say", ""),
                     "components": [f"{c} ({comp_of.get(c, '?')})" for c in b.get("components", [])],
                     "muscle": muscle, "sfx": sfx, "claim": _claim_src(reel, b)})
    idx = d / "index.html"
    idx.write_text(_page(reel, rows), encoding="utf-8")
    proj = _projects_root(projects_root) / name
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "board.md").write_text(_md(reel, rows), encoding="utf-8")
    return idx


def _page(reel, rows):
    e = html.escape
    cards = []
    for r in rows:
        li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs) or "<li>none</li>"
        cards.append(f"""<section class="beat{' hook' if r['hook'] else ''}">
<img src="{r['png']}" alt="beat {r['i']}">
<div><h2>{r['i'] + 1}. {e(r['label'])} <small>{r['t']:g} s{' - HOOK FRAME' if r['hook'] else ''}</small></h2>
<p class="cap" dir="auto">{e(r['caption'])}</p>
<dl><dt>Say</dt><dd dir="auto">{e(r['say'])}</dd>
<dt>Components</dt><dd><ul>{li(r['components'])}</ul></dd>
<dt>Muscle</dt><dd><ul>{li(r['muscle'])}</ul></dd>
<dt>SFX</dt><dd><ul>{li(r['sfx'])}</ul></dd>
<dt>Claim source</dt><dd>{e(r['claim']) or 'none'}</dd></dl></div></section>""")
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Storyboard: {e(reel['name'])}</title>
<style>body{{margin:0;background:#0A0A0A;color:#F4F4F4;font-family:Inter,Arial,sans-serif;padding:32px}}
h1{{font-family:'Bebas Neue',Impact,sans-serif;font-size:48px;margin:0 0 4px}}
.beat{{display:flex;gap:24px;background:#1A1A1A;padding:16px;margin:16px 0;border-left:6px solid #262626}}
.beat.hook{{border-left-color:#E10600}}.beat img{{width:270px;height:480px;object-fit:cover}}
h2{{margin:0 0 8px;font-size:22px}}small{{color:#F4F4F4;opacity:.6;font-weight:400}}
.cap{{background:#0A0A0A;padding:8px 12px;font-weight:700;font-size:20px}}
dt{{font-weight:700;margin-top:8px;color:#E10600;font-size:13px;letter-spacing:.06em;text-transform:uppercase}}dd{{margin:0}}ul{{margin:0;padding-left:18px}}</style></head>
<body><h1>{e(reel['name'])}</h1><p>{e(reel.get('format', ''))} - coach {e(reel.get('coach', '?'))}. Approve or comment per beat before rendering.</p>
{''.join(cards)}</body></html>"""


def _md(reel, rows):
    L = [f"# Storyboard: {reel['name']}", "", f"Format: {reel.get('format', '')}  Coach: {reel.get('coach', '?')}", "",
         "| # | t | Label | Caption | Components | Muscle | SFX | Claim source |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        c = lambda v: (", ".join(v) if isinstance(v, list) else v).replace("|", "/") or "-"
        L.append(f"| {r['i'] + 1} | {r['t']:g} | {c(r['label'])}{' (hook)' if r['hook'] else ''} | {c(r['caption'])} | "
                 f"{c(r['components'])} | {c(r['muscle'])} | {c(r['sfx'])} | {c(r['claim'])} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "shotlist":
        nm = a[a.index("--name") + 1] if "--name" in a else None
        print(shotlist(a[1], name=nm))
    elif len(a) == 2 and a[0] == "board":
        print(board(a[1]))
    else:
        sys.exit("usage: storyboard.py shotlist <format> [--name N] | board projects/<name>/reel.json")
