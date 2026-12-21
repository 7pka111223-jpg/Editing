"""mix(reel_json, manifest=None) -> {"with_music": Path, "no_music": Path}

Voice from source.video over [in, out] (high-passed at 80 Hz) + SFX cues (onset aligned on `t`, per-role peak level)
+ optional music (looped/trimmed, sidechain-ducked under the voice). Both masters are two-pass loudnorm'd to
-14 LUFS. Outputs: TOB_MEDIA/<name>/work/audio/<name>_with-music.wav and <name>_no-music.wav (48 kHz, 16-bit).

When reel.music.file is null the "with music" master is a copy of the no-music master: both files always exist,
so `with_music` is never None.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
REPO = SK.parents[2]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(SK / "engine"))
from roto import ff_popen  # noqa: E402
from build import media_root  # noqa: E402

SR = 48000
TARGET_LUFS = -14.0
TARGET_TP = -1.5  # internal margin; delivery requires <= -1 dBTP after resample/encode
ROLE_DB = {"impact": -8, "whoosh": -10, "pop": -14, "tick": -16, "ding": -12, "buzz": -12, "riser": -14,
           "click": -16, "shutter": -14}
DRIFT_LU = 0.3
MAX_TP = -1.0
DEFAULT_UNDER_VOICE_DB = -18
MUSIC_GAP_OFFSET_DB = 10  # music sits this much louder in gaps; the sidechain pulls it ~10 dB+ down under speech
STEREO = f"aformat=sample_fmts=fltp:sample_rates={SR}:channel_layouts=stereo"


def ff(args, capture=False):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-nostats", "-v", "info" if capture else "error"] + [str(a) for a in args]
    p = ff_popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL)
    _, err = p.communicate()
    err = err.decode(errors="replace")
    if p.returncode:
        raise RuntimeError(f"ffmpeg failed ({p.returncode}): {err[-2000:]}")
    return err


def _resolve(ref, reel_json, name):
    v = Path(ref)
    cands = [v] if v.is_absolute() else [reel_json.parent / v, media_root() / name / v, media_root() / v]
    for c in cands:
        if c.exists():
            return c
    raise FileNotFoundError(f"file not found: {ref}")


def _lufs(path):
    err = ff(["-i", path, "-af", "ebur128", "-f", "null", "-"], capture=True)
    m = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", err[err.rfind("Summary:"):])
    return float(m[-1]) if m and m[-1] != "-inf" else None


def _measure(path):
    err = ff(["-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture=True)
    s = err[err.rfind("Summary:"):]
    i, tp = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", s), re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", s)
    f = lambda m: float(m.group(1)) if m and "inf" not in m.group(1) else None
    return f(i), f(tp)


def _master(src, dst):
    """loudnorm, then verify and trim any drift beyond DRIFT_LU (peak-safe)."""
    _loudnorm(src, dst)
    i, tp = _measure(dst)
    if i is None or abs(i - TARGET_LUFS) <= DRIFT_LU:
        return
    gain = TARGET_LUFS - i
    if tp is not None and tp + gain > MAX_TP:
        gain = MAX_TP - tp
        print(f"warning: {Path(dst).name} loudness limited by true peak ({i + gain:.2f} LUFS)", file=sys.stderr)
    tmp = Path(dst).with_suffix(".fix.wav")
    ff(["-i", dst, "-af", f"volume={gain:.3f}dB", "-ar", SR, "-c:a", "pcm_s16le", tmp])
    tmp.replace(dst)


def _loudnorm(src, dst):
    """Two-pass loudnorm (linear where the signal allows) to -14 LUFS / TP margin."""
    base = f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11"
    err = ff(["-i", src, "-af", base + ":print_format=json", "-f", "null", "-"], capture=True)
    j = json.loads(err[err.rfind("{"):err.rfind("}") + 1])
    if j["input_i"] in ("-inf", "inf"):
        shutil.copy(src, dst)
        return
    af = (f"{base}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    ff(["-i", src, "-af", af, "-ar", SR, "-c:a", "pcm_s16le", dst])


def _load_manifest(manifest):
    p = Path(manifest or SK / "assets" / "sfx" / "manifest.json")
    items = json.loads(p.read_text(encoding="utf-8-sig"))
    by_role = {}
    for it in items:
        by_role.setdefault(it["role"], []).append(it)
    return by_role


def _sfx_bus(cues, dur, tmp, sfx_dir, by_role):
    """Mix all cues into one stereo wav of length dur. cues: [(t, role)]."""
    out = tmp / "sfx.wav"
    seen, ins, chains = {}, [], []
    for t, role in cues:
        if role not in by_role:
            raise ValueError(f"no SFX in manifest for role '{role}' (known: {sorted(by_role)})")
        k = seen.get(role, 0)
        seen[role] = k + 1
        it = by_role[role][k % len(by_role[role])]
        n = len(chains)
        ins += ["-i", sfx_dir / it["file"]]
        gain = ROLE_DB.get(role, -14) - float(it["peak_db"])
        delay = round(t * 1000 - float(it["onset_ms"]))
        pre = f"atrim=start={-delay / 1000:.4f},asetpts=PTS-STARTPTS," if delay < 0 else ""
        post = f",adelay={delay}|{delay}" if delay > 0 else ""
        chains.append(f"[{n + 1}:a]{STEREO},{pre}volume={gain:.2f}dB{post}[s{n}]")
    labels = "".join(f"[s{i}]" for i in range(len(chains)))
    fg = (f"anullsrc=r={SR}:cl=stereo,atrim=0:{dur:.4f}[base];" + ";".join(chains) +
          f";[base]{labels}amix=inputs={len(chains) + 1}:normalize=0:duration=first,atrim=0:{dur:.4f}[o]")
    ff(["-f", "lavfi", "-t", f"{dur:.4f}", "-i", f"anullsrc=r={SR}:cl=stereo", *ins, "-filter_complex", fg,
        "-map", "[o]", "-c:a", "pcm_f32le", out])
    return out


def mix(reel_json, manifest=None):
    reel_json = Path(reel_json)
    reel = json.loads(reel_json.read_text(encoding="utf-8-sig"))
    name = reel["name"]
    s = reel["source"]
    t_in = s.get("in", 0)
    dur = reel.get("duration") or (s["out"] - t_in)
    src = _resolve(s["video"], reel_json, name)
    sfx_dir = media_root() / "sfx"
    outdir = media_root() / name / "work" / "audio"
    outdir.mkdir(parents=True, exist_ok=True)
    out = {"with_music": outdir / f"{name}_with-music.wav", "no_music": outdir / f"{name}_no-music.wav"}
    cues = sorted((float(c["t"]), c.get("role", "click")) for c in reel.get("sfx", []))
    music = reel.get("music") or {}

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        voice = tmp / "voice.wav"
        ff(["-ss", t_in, "-t", f"{dur:.4f}", "-i", src, "-vn", "-af",
            f"{STEREO},highpass=f=80,apad=whole_dur={dur:.4f},atrim=0:{dur:.4f}", "-c:a", "pcm_f32le", voice])
        sfx = _sfx_bus(cues, dur, tmp, sfx_dir, _load_manifest(manifest)) if cues else None

        pre = tmp / "pre_no.wav"
        if sfx:
            ff(["-i", voice, "-i", sfx, "-filter_complex", "amix=inputs=2:normalize=0:duration=first[o]",
                "-map", "[o]", "-c:a", "pcm_f32le", pre])
        else:
            pre = voice
        _master(pre, out["no_music"])

        if not music.get("file"):
            shutil.copy(out["no_music"], out["with_music"])
            return out

        mfile = _resolve(music["file"], reel_json, name)
        mus = tmp / "music.wav"
        fade = min(0.4, dur / 2)
        ff(["-stream_loop", "-1", "-i", mfile, "-t", f"{dur:.4f}", "-vn", "-af",
            f"{STEREO},afade=t=out:st={dur - fade:.4f}:d={fade:.4f}", "-c:a", "pcm_f32le", mus])
        v_l, m_l = _lufs(voice), _lufs(mus)
        under = float(music.get("under_voice_db", DEFAULT_UNDER_VOICE_DB))
        gain = (v_l + under + MUSIC_GAP_OFFSET_DB - m_l) if (v_l is not None and m_l is not None) else under
        parts = [f"[0:a]asplit=2[vo][key]", f"[3:a]volume={gain:.2f}dB[mg]",
                 "[mg][key]sidechaincompress=threshold=0.005:ratio=3:attack=20:release=300:makeup=1[md]"]
        ins = ["-i", voice, "-i", sfx or voice, "-i", voice, "-i", mus]
        if sfx:
            parts.append("[vo][1:a][md]amix=inputs=3:normalize=0:duration=first[o]")
        else:
            parts.append("[vo][md]amix=inputs=2:normalize=0:duration=first[o]")
        pre_w = tmp / "pre_with.wav"
        ff([*ins, "-filter_complex", ";".join(parts), "-map", "[o]", "-c:a", "pcm_f32le", pre_w])
        _master(pre_w, out["with_music"])
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("reel_json")
    r = mix(ap.parse_args().reel_json)
    print(json.dumps({k: str(v) for k, v in r.items()}, indent=2))
