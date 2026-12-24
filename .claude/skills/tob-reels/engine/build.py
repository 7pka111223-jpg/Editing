"""build(reel_json, out_dir) -> out_dir/reel.html: reel inlined, fonts as file URLs, plate/cut-out paths under TOB_MEDIA."""
import base64
import json
import os
import re
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
REPO = ENGINE.parents[3]
DESIGN = REPO / "design" / "tripleonebars"
THREE_COMPONENTS = ("glass-card", "badge")


sys.path.insert(0, str(ENGINE))
from tobenv import load_reel, media_root  # noqa: E402,F401  (media_root is defined once, in tobenv)


def _js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build(reel_json, out_dir, graphics_only=False):
    """graphics_only (R8): mount no plate or cut-out; render with --alpha for a transparent background."""
    reel_json, out_dir = Path(reel_json), Path(out_dir)
    reel = load_reel(reel_json)
    reel.setdefault("fps", 30)
    reel.setdefault("size", [1080, 1920])
    reel.setdefault("layers", [])
    for l in reel["layers"]:
        # R3: quiz feedback is a build-time expansion into reel.effects (no runtime event bus)
        if l.get("component") == "quiz":
            p = l.get("props") or {}
            if "reveal_at" in p and "correct" in p:
                at = l["in"] + p["reveal_at"]
                fx = ({"type": "outline", "color": "chalk", "width": 6, "glow": 12} if p["correct"]
                      else {"type": "tint", "color": "red"})
                reel.setdefault("effects", []).append({**fx, "in": at, "out": l["out"]})
    muscles = json.loads((ENGINE.parent / "assets" / "muscles.json").read_text(encoding="utf-8"))
    root = media_root() / reel.get("name", reel_json.parent.name)
    beats, fallbacks, bodies = [], [], []
    for bi, m in enumerate(reel.get("muscles") or []):
        if m.get("mode") != "body":
            beats.append(m)
            continue
        # R6: on-body beats need a track with ok_ratio >= 0.9, else they render as the anatomy figure
        tp = root / "work" / "muscles" / f"{m['muscle']}_{m['in']:g}.json"   # same name as scripts/muscles_track.py
        reason = None
        if not tp.is_file():
            reason = f"no track file ({tp.name}): run scripts/muscles_track.py"
        else:
            tr = json.loads(tp.read_text(encoding="utf-8-sig"))
            if tr.get("ok_ratio", 0) < 0.9:
                reason = tr.get("reason") or f"ok_ratio {tr.get('ok_ratio')} < 0.9"
        if reason:
            fallbacks.append({"beat": bi, "muscle": m["muscle"], "in": m["in"], "out": m["out"],
                              "reason": reason})
            beats.append({**m, "mode": "figure"})
        else:
            bodies.append({"muscle": m["muscle"], "in": m["in"], "out": m["out"], "side": m.get("side", "both"),
                           "frames": tr["frames"]})
    if reel.get("muscles"):
        (root / "work").mkdir(parents=True, exist_ok=True)
        (root / "work" / "fallbacks.json").write_text(json.dumps(fallbacks, indent=1), encoding="utf-8")
    if bodies:
        reel["_body_muscles"] = bodies
    for i, m in enumerate(x for x in beats if x.get("mode") == "figure"):
        # figure beats (also the on-body fallback) become ordinary anatomy layers
        info = next((u for u in muscles if u["id"] == m["muscle"]), None)
        if info is None:
            raise ValueError(f"unknown muscle '{m['muscle']}': expected one of {', '.join(u['id'] for u in muscles)}")
        props = {"muscle": m["muscle"], "view": m.get("view") or info["views"][0],
                 "side": "right" if m.get("side") == "right" else "left", "label_lang": m.get("label_lang") or reel.get("lang", "en")}
        for k in ("assist", "turn_at"):
            if k in m:
                props[k] = m[k]
        reel["layers"].append({"id": f"figure-{m['muscle']}-{i}", "component": "anatomy", "depth": "front",
                               "in": m["in"], "out": m["out"], "props": props})
    if any(l.get("component") == "anatomy" for l in reel["layers"]):
        reel["_muscles"] = muscles
        reel["_anatomy"] = {v: (ENGINE.parent / "assets" / "anatomy" / f"{v}.svg").read_text(encoding="utf-8") for v in ("front", "back")}
    if not graphics_only and (reel.get("plate") is not None or reel.get("source") is not None):
        work = root / "work"

        def frames(sub):
            d = work / sub
            return sorted(int(p.stem) for p in d.glob("*.*") if p.stem.isdigit()) if d.is_dir() else []
        reel["_media"] = {
            "root": root.as_uri(),
            "plate": (work / "plate").as_uri(),
            "cut": (work / "cut").as_uri(),
            "matte": (work / "matte").as_uri(),
            "plate_frames": len(frames("plate")),
            "cut_frames": frames("cut"),
            "matte_frames": frames("matte"),
        }
    cap = root / "work" / "captions.json"
    if cap.is_file():
        reel["_captions"] = json.loads(cap.read_text(encoding="utf-8-sig"))
    for l in reel["layers"]:
        if l.get("component") == "tracked":
            tid = (l.get("props") or {}).get("track")
            tp = root / "work" / "tracks" / f"{tid}.json"
            if tid and tp.is_file():
                reel.setdefault("_tracks", {})[tid] = json.loads(tp.read_text(encoding="utf-8-sig"))
    importmap = ""
    if any(l.get("component") in THREE_COMPONENTS for l in reel["layers"]):
        tdir = ENGINE / "node_modules" / "three"
        if not (tdir / "build" / "three.module.js").is_file():
            raise FileNotFoundError("three not installed: run npm install in " + str(ENGINE))
        main, addons = (tdir / "build" / "three.module.js").as_uri(), (tdir / "examples" / "jsm").as_uri() + "/"
        reel["_three"] = {"main": main, "addons": addons,
                          "bebas_b64": base64.b64encode((DESIGN / "fonts" / "BebasNeue.ttf").read_bytes()).decode()}
        importmap = '<script type="importmap">' + json.dumps({"imports": {"three": main, "three/addons/": addons}}) + "</script>"
    tokens = json.loads((DESIGN / "tokens.json").read_text(encoding="utf-8"))
    css = (DESIGN / "tokens.css").read_text(encoding="utf-8")
    css = re.sub(r"url\((fonts/[^)]+)\)", lambda m: f"url({(DESIGN / m.group(1)).as_uri()})", css)
    comps = "".join(f"<script>\n{p.read_text(encoding='utf-8')}\n</script>\n"
                    for p in sorted((ENGINE / "components").glob("*.js")) if not p.name.startswith("._"))
    html = (ENGINE / "reel.html").read_text(encoding="utf-8")
    subs = {
        "__IMPORTMAP__": importmap, "__LANG__": reel.get("lang", "en"), "__NAME__": reel.get("name", "reel"),
        "__TOKENS_CSS__": css, "__REEL__": _js(reel), "__TOKENS__": _js(tokens),
        "__RUNTIME__": (ENGINE / "runtime.js").read_text(encoding="utf-8"), "__COMPONENTS__": comps,
    }
    html = re.sub("|".join(map(re.escape, subs)), lambda m: subs[m.group(0)], html)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "reel.html"
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: build.py projects/<name>/reel.json <out_dir>")
    print(build(Path(sys.argv[1]), Path(sys.argv[2])))
