"""SFX kit for tob-reels. Audio files live in TOB_MEDIA/sfx/ and never go into git.

`sfx_kit.py sync`  downloads the sounds listed in the committed assets/sfx/manifest.json that are missing locally
                   (run automatically by `scripts/install-ml.sh tobreels`).
`sfx_kit.py fetch` searches Openverse again and rebuilds manifest.json + CREDITS.md (only to change the sound set).

Only CC0 and CC-BY items (Openverse, source freesound, <= 3 s) are accepted; each item's licence is re-verified by ID
against /v1/audio/<id>/ before download.
"""
import argparse
import json
import ssl
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

SK = Path(__file__).resolve().parents[1]
REPO = SK.parents[2]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(SK / "engine"))
from roto import ff_popen  # noqa: E402  (retries ffmpeg on 0xC0000142)
from build import media_root  # noqa: E402

API = "https://api.openverse.org/v1/audio/"
ROLES = ["impact", "pop", "tick", "ding", "buzz", "whoosh", "riser", "click", "shutter"]
QUERIES = {
    "impact": ["impact hit", "boom impact", "punch hit"],
    "pop": ["pop", "bubble pop", "cartoon pop"],
    "tick": ["tick", "clock tick", "tick tock"],
    "ding": ["ding", "bell ding", "notification chime"],
    "buzz": ["buzzer", "wrong buzzer", "error buzz"],
    "whoosh": ["whoosh", "swoosh", "air whoosh"],
    "riser": ["riser", "rising sweep", "build up riser"],
    "click": ["click", "mouse click", "button click"],
    "shutter": ["camera shutter", "shutter click", "camera snap"],
}
ALLOWED = {"cc0", "by"}
MAX_MS = 3000
ONSET_DB = -30.0
PER_ROLE = 2
UA = "tob-reels-sfx-kit/1.0 (TripleOneBars)"


def _ssl_context():
    try:
        import truststore
        return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    except ImportError:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())


def _open(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=timeout, context=_ssl_context())


def http_json(url):
    with _open(url) as r:
        return json.loads(r.read().decode("utf-8"))


def http_download(url, dest):
    with _open(url, timeout=120) as r:
        Path(dest).write_bytes(r.read())


def ok_item(it):
    lic = (it.get("license") or "").lower()
    dur = it.get("duration")
    if lic == "by" and not (it.get("creator") or "").strip():
        return False  # CC-BY needs an attributable creator
    return lic in ALLOWED and dur is not None and 0 < dur <= MAX_MS


def filter_items(results):
    return [i for i in results if ok_item(i)]


def search(role, term=None, get_json=http_json, delay=1.0):
    q = urllib.parse.urlencode({"q": term or QUERIES[role][0], "license": "cc0,by", "source": "freesound",
                                "page_size": 20})
    if delay:
        time.sleep(delay)
    return filter_items(get_json(f"{API}?{q}").get("results", []))


def verify(item, get_json=http_json, delay=1.0):
    """Re-fetch the item by ID and return it if it is still CC0/CC-BY and short enough, else None."""
    if delay:
        time.sleep(delay)
    d = get_json(f"{API}{item['id']}/")
    return d if ok_item(d) else None


def analyse(path):
    """{"peak_db", "onset_ms", "duration_ms"} from the decoded file (mono, 48 kHz)."""
    p = ff_popen(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "48000", "-"],
                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = p.communicate()
    if p.returncode:
        raise RuntimeError(err.decode(errors="replace"))
    x = np.abs(np.frombuffer(out, dtype="<f4"))
    if not len(x) or x.max() <= 0:
        raise ValueError(f"silent or empty audio: {path}")
    thr = 10 ** (ONSET_DB / 20)
    idx = np.nonzero(x >= thr)[0]
    return {"peak_db": round(float(20 * np.log10(x.max())), 2),
            "onset_ms": round(float(idx[0]) / 48.0, 1) if len(idx) else 0.0,
            "duration_ms": round(len(x) / 48.0)}


def _ext(item):
    ft = (item.get("filetype") or Path(urllib.parse.urlparse(item["url"]).path).suffix.lstrip(".") or "mp3").lower()
    return ft.lstrip(".")


def fetch(out_dir=None, manifest_path=None, credits_path=None, get_json=http_json, download=http_download, delay=1.0,
          log=print):
    out_dir = Path(out_dir or media_root() / "sfx")
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir = SK / "assets" / "sfx"
    manifest_path = Path(manifest_path or asset_dir / "manifest.json")
    credits_path = Path(credits_path or asset_dir / "CREDITS.md")
    manifest, seen = [], set()
    for role in ROLES:
        n = 0
        for term in QUERIES[role]:
            if n >= PER_ROLE:
                break
            try:
                cands = search(role, term, get_json, delay)
            except Exception as e:  # network hiccup: try the next term
                log(f"  {role}: search '{term}' failed: {e}")
                continue
            for c in cands:
                if n >= PER_ROLE:
                    break
                if c["id"] in seen:
                    continue
                try:
                    v = verify(c, get_json, delay)
                    if not v:
                        continue
                    n_next = n + 1
                    dest = out_dir / f"{role}_{n_next}.{_ext(v)}"
                    download(v["url"], dest)
                    a = analyse(dest)
                    if a["duration_ms"] > MAX_MS + 100:
                        dest.unlink(missing_ok=True)
                        continue
                except Exception as e:
                    log(f"  {role}: skip {c['id']}: {e}")
                    continue
                n = n_next
                seen.add(c["id"])
                lic = v["license"].lower()
                manifest.append({
                    "role": role, "id": v["id"], "license": lic, "license_version": v.get("license_version"),
                    "license_url": v.get("license_url"), "title": v.get("title"), "creator": v.get("creator"),
                    "url": v.get("foreign_landing_url") or v.get("url"), "file": dest.name,
                    "peak_db": a["peak_db"], "onset_ms": a["onset_ms"]})
                log(f"  {role}_{n}: {v['id']} ({lic}) {v.get('title')}")
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    credits_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    credits_path.write_text(credits_md(manifest), encoding="utf-8")
    return manifest


def credits_md(manifest):
    lines = ["# SFX credits", "",
             "Sound effects fetched by `scripts/sfx_kit.py fetch` from Openverse (source: Freesound). Only CC0 and CC-BY",
             "items are used. The audio files live under `TOB_MEDIA/sfx/` and are not committed.", ""]
    for m in manifest:
        lic = m["license"].upper() + (f" {m['license_version']}" if m.get("license_version") else "")
        lic_txt = f"[{lic}]({m['license_url']})" if m.get("license_url") else lic
        lines += [f"- **{m.get('title') or m['id']}** by {m.get('creator') or 'unknown'} — {lic_txt} — "
                  f"role `{m['role']}` (`{m['file']}`) — Openverse ID `{m['id']}` — {m['url']}"]
    return "\n".join(lines) + "\n"


def sync(out_dir=None, manifest_path=None, get_json=http_json, download=http_download, delay=1.0, log=print):
    """Download the committed manifest's items that are missing from TOB_MEDIA/sfx, under their manifest file names.

    Each missing item's licence is re-verified by ID first; the manifest and CREDITS.md are never rewritten, so every
    machine gets the same, already-credited sounds. Returns the list of manifest entries still missing afterwards.
    """
    out_dir = Path(out_dir or media_root() / "sfx")
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = Path(manifest_path or SK / "assets" / "sfx" / "manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    missing = []
    for m in manifest:
        dest = out_dir / m["file"]
        if dest.is_file() and dest.stat().st_size > 0:
            continue
        try:
            v = verify(m, get_json, delay)
            if not v:
                log(f"  {m['file']}: {m['id']} is no longer CC0/CC-BY or too long; skipped (run `fetch` to replace)")
                missing.append(m)
                continue
            part = dest.with_name(dest.name + ".part")
            for attempt in (1, 2):  # one retry: transient resets (e.g. WinError 10054) are common on this network
                try:
                    download(v["url"], part)
                    break
                except OSError:
                    if attempt == 2:
                        raise
                    time.sleep(2)
            part.replace(dest)
            log(f"  {m['file']}: downloaded ({m['id']})")
        except Exception as e:
            log(f"  {m['file']}: download failed: {e}")
            missing.append(m)
    return missing


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch", help="search Openverse, rebuild manifest.json + CREDITS.md, download")
    sub.add_parser("sync", help="download the committed manifest's missing files (used by install-ml.sh tobreels)")
    args = ap.parse_args(argv)
    if args.cmd == "sync":
        missing = sync()
        print(f"sfx: {'all files present' if not missing else f'{len(missing)} missing'} in {media_root() / 'sfx'}")
        return 1 if missing else 0
    m = fetch()
    missing = [r for r in ROLES if not any(i["role"] == r for i in m)]
    print(f"{len(m)} items; roles missing: {missing or 'none'}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
