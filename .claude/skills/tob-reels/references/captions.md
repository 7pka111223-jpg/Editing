# Captions

`scripts/captions.py` turns the user's transcript into `TOB_MEDIA/<name>/work/captions.json`; the engine mounts it as a system layer.

```
$PY $S/captions.py talk.srt   --kind srt   --out <TOB_MEDIA>/<name>/work/captions.json
$PY $S/captions.py talk.json  --kind words --out <TOB_MEDIA>/<name>/work/captions.json
$PY $S/captions.py talk.txt   --kind text  --audio talk.wav --allow-whisper --out <TOB_MEDIA>/<name>/work/captions.json
```

- `srt`: cue timings are kept. `words`: Deepgram/Whisper word-timed JSON. `text`: plain text, aligned by Whisper large-v3; pass `--allow-whisper` **only when the user asked for Whisper**. Without it the script prints `NEEDS INPUT:` and exits: relay that to the user, don't work around it.
- Wording is never rewritten. Phrases are 2-5 words, one line, split at pauses (0.5 s).
- Mark the one Triple Red keyword of a phrase with `*word*` in the transcript; a second marker in the same phrase is ignored with a warning.
- Arabic renders in Cairo 900, English tokens in Bebas Neue uppercase, digits as numerals, bidi-isolated (`السكوات 3 SETS` keeps reading order). Pillow cannot shape Arabic; all text is rendered in Chromium.
- Placement: bottom edge 1450 by default, clamped into the safe area (never above y 210 + height, never below 1500). A layer's `caption_y` moves captions while it is active. Captions hide while a `holds_screen` layer is on.
- Review: read the phrases against the transcript, check English loanwords and numbers, check that the keyword block is the word that carries the message. The coach corrects Arabic wording; you do not.
