# Music

Jeff's Shorts carry a low bass-heavy bed about 15-20 dB under the voice, ducked. TOB: **the bed sits 18-20 dB under the voice** (`music.under_voice_db: -18`, sidechain-ducked while the coach speaks).

- **Laptop (default):** the user's licensed track (`music.file` = path under `TOB_MEDIA` or an absolute path) or **none** (`music.file: null`). `deliver.py` always writes two masters: `<name>.mp4` (with music; a copy of the no-music master when no file is set) and `<name>_no-music.mp4`, so the user can add a trending sound in the Instagram app. Never download or pick music yourself: ask.
- **Cloud / GPU box:** generate a bed with ACE-Step: `vendor/.venvs/acestep/bin/python scripts/music.py "calm dark instrumental bed, low bass" --duration 34 --bpm 80 --out <TOB_MEDIA>/<name>/music/bed.wav` (install: `scripts/install-ml.sh acestep`; first run downloads ~10 GB; CPU ≈ 46 s per 10 s clip, ~13.5 GB RAM). Ask for a few seconds more than the reel and trim; outputs can end in silence.
- Music never drives the cut.
- Done when `mix.py` output measures −14 ± 1 LUFS for both masters ([qa.md](qa.md)).
