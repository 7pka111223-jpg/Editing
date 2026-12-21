"""Regenerate assets/anatomy/front.svg and back.svg from the react-body-highlighter polygon data (MIT).
Restyled to TOB (graphite body, chalk 1.5 px outline); hand-drawn lats / side delts / rear delts added on top."""
import json
from pathlib import Path

A = Path(__file__).resolve().parents[1] / "assets" / "anatomy"
DATA = json.loads((A / "upstream-body-data.json").read_text(encoding="utf-8"))

FRONT_MAP = {"chest": "chest", "obliques": "obliques", "abs": "abs", "biceps": "biceps", "triceps": "triceps",
             "front-deltoids": "front-delts", "forearm": "forearms", "quadriceps": "quads", "calves": "calves",
             "neck": "neck", "head": "head", "abductors": "abductors", "knees": "knees"}
BACK_MAP = {"trapezius": "traps", "back-deltoids": "back-deltoids", "upper-back": "upper-back", "triceps": "triceps",
            "lower-back": "lower-back", "forearm": "forearms", "gluteal": "glutes", "adductor": "adductors",
            "hamstring": "hamstrings", "calves": "calves", "head": "head", "knees": "knees"}


def mirror(pts):
    return [(1000 - x, y) for x, y in pts]


def poly(pts):
    return "M" + " L".join(f"{x} {y}" for x, y in pts) + " Z"


# hand-drawn additions, figure space (viewBox 0 0 1000 2000), left half then mirrored
FRONT_SIDE_DELT = [(245, 371), (190, 385), (160, 440), (165, 515), (200, 478), (204, 408)]
BACK_REAR_DELT = [(294, 370), (240, 388), (212, 430), (222, 500), (243, 494), (272, 464)]
BACK_SIDE_DELT = [(240, 388), (174, 443), (183, 536), (222, 500), (212, 430)]
BACK_LATS = [(290, 560), (372, 545), (440, 640), (468, 740), (474, 860), (430, 900), (380, 862), (353, 834), (340, 753), (335, 700)]


def two(pts):
    return poly(pts) + " " + poly(mirror(pts))


def svg(view):
    mp = FRONT_MAP if view == "front" else BACK_MAP
    src = DATA["anterior" if view == "front" else "posterior"]
    out = []
    for g in src:
        if g["muscle"] not in mp:
            continue
        d = " ".join("M" + " L".join(_pairs(s)) + " Z" for s in g["svgPoints"])
        out.append(f'<path id="m-{mp[g["muscle"]]}" d="{d}"/>')
    if view == "front":
        out.append(f'<path id="m-side-delts" d="{two(FRONT_SIDE_DELT)}"/>')
    else:
        out.append(f'<path id="m-rear-delts" d="{two(BACK_REAR_DELT)}"/>')
        out.append(f'<path id="m-side-delts" d="{two(BACK_SIDE_DELT)}"/>')
        out.append(f'<path id="m-lats" d="{two(BACK_LATS)}"/>')
    body = "\n  ".join(out)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 2000">\n'
            '<g fill="#262626" stroke="#F4F4F4" stroke-width="1.5" stroke-linejoin="round">\n  ' + body + "\n</g>\n</svg>\n")


def _pairs(s):
    n = s.split()
    return [f"{n[i]} {n[i + 1]}" for i in range(0, len(n), 2)]


if __name__ == "__main__":
    for v in ("front", "back"):
        (A / f"{v}.svg").write_text(svg(v), encoding="utf-8")
        print("wrote", v)
