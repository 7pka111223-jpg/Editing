"""Captions builder: transcript -> work/captions.json phrases.

build_captions(transcript, kind, audio, allow_whisper=False) -> [{tin, tout, tokens:[{text, lang}], keyword}]
kind: "srt" (cue timings), "words" (Deepgram/Whisper word-timed JSON), "text" (plain text; needs audio + consent,
aligned to Whisper large-v3 word timings). Transcript wording is never rewritten.
"""
import argparse
import json
import math
import re
import sys
import warnings
from pathlib import Path

MAX_WORDS = 5
PAUSE = 0.5
_AR = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]")
_DIGIT = re.compile(r"^[\W_]*[0-9\u0660-\u0669\u06F0-\u06F9]+([.,:/x%\u066B\u066C][0-9\u0660-\u0669\u06F0-\u06F9]+)*[\W_]*$")
_TIME = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)")


class NeedsInput(Exception):
    pass


def lang_of(text):
    if _AR.search(text):
        return "ar"
    if _DIGIT.match(text):
        return "num"
    return "en"


def _tokens(words):
    """Strip *keyword* markers; returns (tokens, keyword index or None). Extra markers are warned and ignored."""
    toks, kw = [], None
    for w in words:
        if len(w) > 2 and w.startswith("*") and w.endswith("*"):
            if kw is None:
                kw = len(toks)
            else:
                warnings.warn(f"more than one keyword marked in phrase {' '.join(words)!r}; keeping the first")
        w = w.replace("*", "")
        if w:
            toks.append({"text": w, "lang": lang_of(w)})
    return toks, kw


def _sizes(n):
    """Split n words into the fewest phrases of <= MAX_WORDS, evenly."""
    k = max(1, math.ceil(n / MAX_WORDS))
    base, extra = divmod(n, k)
    return [base + (1 if i < extra else 0) for i in range(k)]


def _phrase(tin, tout, words):
    toks, kw = _tokens(words)
    return {"tin": round(tin, 3), "tout": round(tout, 3), "tokens": toks, "keyword": kw}


def _ts(m):
    h, mi, s, ms = m
    return int(h) * 3600 + int(mi) * 60 + int(s) + int(ms.ljust(3, "0")[:3]) / 1000


def _from_srt(text):
    out = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").lstrip("\ufeff").strip()):
        lines = [l for l in block.split("\n") if l.strip()]
        ti = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if ti is None:
            continue
        a, b = (_TIME.search(x).groups() for x in lines[ti].split("-->"))
        t0, t1 = _ts(a), _ts(b)
        words = " ".join(lines[ti + 1:]).split()
        if not words:
            continue
        i, groups = 0, []
        for s in _sizes(len(words)):
            groups.append(words[i:i + s])
            i += s
        weights = [sum(len(w.replace("*", "")) + 1 for w in g) for g in groups]
        tot, acc = sum(weights), 0
        for g, w in zip(groups, weights):
            out.append(_phrase(t0 + (t1 - t0) * acc / tot, t0 + (t1 - t0) * (acc + w) / tot, g))
            acc += w
    return out


def _word_list(data):
    if isinstance(data, dict):
        if "words" in data:
            ws = data["words"]
        elif "segments" in data:
            ws = [w for s in data["segments"] for w in s.get("words", [])]
        else:  # Deepgram
            ws = data["results"]["channels"][0]["alternatives"][0]["words"]
    else:
        ws = data
    out = []
    for w in ws:
        txt = (w.get("punctuated_word") or w.get("word") or w.get("text") or "").strip()
        if txt:
            out.append({"word": txt, "start": float(w["start"]), "end": float(w["end"])})
    return out


def _from_words(words):
    out, run = [], []

    def flush():
        i = 0
        for s in _sizes(len(run)) if run else []:
            g = run[i:i + s]
            out.append(_phrase(g[0]["start"], g[-1]["end"], [w["word"] for w in g]))
            i += s
        run.clear()
    for w in words:
        if run and w["start"] - run[-1]["end"] > PAUSE:
            flush()
        run.append(w)
    flush()
    return out


def align_text_to_words(text, words):
    """Spread the user's own tokens over recognised word timings (the text is kept verbatim)."""
    toks = text.split()
    N, W = len(toks), len(words)
    if not N or not W:
        return []
    out, i = [], 0
    for s in _sizes(N):
        a, b = i, i + s
        w0 = min(W - 1, a * W // N)
        w1 = min(W - 1, max(w0, math.ceil(b * W / N) - 1))
        out.append(_phrase(words[w0]["start"], words[w1]["end"], toks[a:b]))
        i = b
    return out


def _whisper_words(audio):
    try:
        import whisper
    except ImportError:
        raise RuntimeError("openai-whisper is not installed; run: "
                           "<track venv python> -m pip install openai-whisper "
                           "(vendor/.venvs/track/bin/python, or vendor\\.venvs\\track\\Scripts\\python.exe on Windows)")
    model = whisper.load_model("large-v3")
    return _word_list(model.transcribe(str(audio), word_timestamps=True))


def build_captions(transcript, kind, audio, allow_whisper=False):
    transcript = Path(transcript)
    if kind == "text":
        if audio is None or not allow_whisper:
            raise NeedsInput("send an SRT with timings, or allow Whisper large-v3")
        return align_text_to_words(transcript.read_text(encoding="utf-8-sig"), _whisper_words(audio))
    if kind == "srt":
        return _from_srt(transcript.read_text(encoding="utf-8-sig"))
    if kind == "words":
        return _from_words(_word_list(json.loads(transcript.read_text(encoding="utf-8-sig"))))
    raise ValueError(f"unknown transcript kind {kind!r}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build work/captions.json from a transcript")
    ap.add_argument("transcript")
    ap.add_argument("--kind", choices=["srt", "text", "words"], required=True)
    ap.add_argument("--audio")
    ap.add_argument("--allow-whisper", action="store_true")
    ap.add_argument("--out", required=True, help="work/captions.json")
    a = ap.parse_args(argv)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
    from tobenv import expand_media
    a.transcript, a.audio, a.out = expand_media(a.transcript), expand_media(a.audio), expand_media(a.out)
    try:
        caps = build_captions(Path(a.transcript), a.kind, Path(a.audio) if a.audio else None, a.allow_whisper)
    except NeedsInput as e:
        sys.exit(f"NEEDS INPUT: {e}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(caps, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(caps)} phrases -> {a.out}")


if __name__ == "__main__":
    main()
