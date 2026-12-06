#!/usr/bin/env python3
"""Local speech-to-text with word timestamps (faster-whisper), tuned for Egyptian Arabic. CPU or GPU.

    vendor/.venvs/asr/bin/python scripts/transcribe.py talk.mp4 --out talk.words.json --srt talk.srt

Install first: scripts/install-ml.sh asr (see PLAYBOOK for the model choice and measured accuracy).

Output JSON has the shape of a Deepgram /v1/listen response
(results.channels[0].alternatives[0].{transcript, words[{word, punctuated_word, start, end, confidence}]}),
so rough-cut and storyboard can use it wherever they expect a Deepgram transcript. --srt writes short caption
cues (≤7 words / 3.5 s, split at punctuation) for t1motion and editors.

--model: a name from MODELS below, a faster-whisper alias (large-v3, large-v3-turbo), a Hugging Face repo
of a CTranslate2 model, or a local CTranslate2 folder. Never overwrites outputs.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    # Whisper large-v3 (MIT): lowest word error of the licensed local models in our Egyptian test, but it
    # tidies speech (drops stutters, fillers, sometimes the last seconds) and runs ~1.7x real time on CPU.
    "large": "large-v3",
    # Default. Egyptian Arabic + English code-switching fine-tune of large-v3-turbo (MIT), ~0.55x real time
    # on CPU. Verbatim (keeps stutters and fillers, which rough-cut needs), English words in Latin script,
    # numbers as digits (which captions need).
    "egy": ROOT / "vendor" / "models" / "asr" / "egy-codeswitch-turbo-ct2",
}
DEFAULT_MODEL = "egy"


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def merge_article(words):
    """Join a bare Arabic article to the Latin word after it: 'ال' + 'experiments' -> 'الـexperiments'."""
    out = []
    for w in words:
        prev = out[-1] if out else None
        if prev and prev["word"] in ("ال", "الـ") and w["word"][:1].isascii() and w["word"][:1].isalpha():
            prev.update(word="الـ" + w["word"], punctuated_word="الـ" + w["punctuated_word"], end=w["end"],
                        confidence=min(prev["confidence"], w["confidence"]))
        else:
            out.append(dict(w))
    return out


def caption_cues(words, max_words=7, max_secs=3.5):
    """Short caption cues from word timings: break at punctuation, max_words or max_secs."""
    cues, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w["end"] - cur[0]["start"] > max_secs):
            cues.append(cur); cur = []
        cur.append(w)
        if w["punctuated_word"][-1:] in ".!?؟،,؛":
            cues.append(cur); cur = []
    if cur:
        cues.append(cur)
    return [(c[0]["start"], c[-1]["end"], " ".join(x["punctuated_word"] for x in c)) for c in cues]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="audio or video file")
    ap.add_argument("--out", required=True, help="Deepgram-shaped words JSON")
    ap.add_argument("--srt", help="also write an SRT")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--language", default="ar", help="ISO code; 'auto' to detect")
    ap.add_argument("--beam", type=int, default=5)
    ap.add_argument("--no-vad", action="store_true", help="keep silence detection off (it trims music/noise)")
    a = ap.parse_args()

    for p in (a.out, a.srt):
        if p and Path(p).exists():
            ap.error(f"{p} exists; refusing to overwrite")

    model = str(MODELS.get(a.model, a.model))
    if a.model == "egy" and not Path(model).exists():
        sys.exit(f"model '{a.model}' is not installed: run scripts/install-ml.sh asr")

    from faster_whisper import WhisperModel
    import ctranslate2
    gpu = ctranslate2.get_cuda_device_count() > 0
    t0 = time.time()
    m = WhisperModel(model, device="cuda" if gpu else "cpu", compute_type="float16" if gpu else "int8",
                     cpu_threads=os.cpu_count() or 4)
    segs, info = m.transcribe(a.input, language=None if a.language == "auto" else a.language,
                              beam_size=a.beam, word_timestamps=True, vad_filter=not a.no_vad,
                              condition_on_previous_text=False)
    words, cues, texts = [], [], []
    for s in segs:
        text = s.text.strip()
        if not text:
            continue
        texts.append(text)
        cues.append((s.start, s.end, text))
        for w in s.words or []:
            tok = w.word.strip()
            if tok:
                words.append({"word": tok.strip(".,!?؟،؛:\"'"), "punctuated_word": tok,
                              "start": round(w.start, 3), "end": round(w.end, 3),
                              "confidence": round(w.probability, 3)})
    words = merge_article(words)
    took = time.time() - t0

    out = {"metadata": {"model": model, "language": info.language, "duration": round(info.duration, 3),
                        "created_by": "scripts/transcribe.py (faster-whisper)", "seconds": round(took, 1)},
           "results": {"channels": [{"alternatives": [{"transcript": " ".join(texts), "words": words}]}]}}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1))
    if a.srt:
        cues = caption_cues(words) or cues
        Path(a.srt).write_text("".join(f"{i}\n{srt_time(st)} --> {srt_time(en)}\n{tx}\n\n"
                                       for i, (st, en, tx) in enumerate(cues, 1)), encoding="utf-8")
    print(f"{len(words)} words, {info.duration:.1f}s of audio in {took:.0f}s on {'GPU' if gpu else 'CPU'} -> {a.out}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
