# QA

`$PY $S/qa.py <TOB_MEDIA>/<name>/out/<name>.mp4 --reel projects/<name>/reel.json` writes `<stem>_qa.md`, `<stem>_contact.png`, `<stem>_safezone.png` next to the mp4. Run it on **both** masters.

**Measured (must all pass):** 1080x1920, 30 fps, duration = `reel.duration` ± 1 frame, loudness −14 ± 1 LUFS, true peak ≤ −1 dBTP, frame 0 mean luma > 20. Delivery encode: H.264 High yuv420p BT.709 CRF 18 `+faststart`, AAC 48 kHz 192 kb/s.

**Palette report** (needs `--reel`): a graphics-only render counted against the TOB tokens; an off-palette colour is a bug in a layer.

**Look yourself:** open the contact sheet (hook at frame 0, caption on screen, no empty stretch, muscles on the right body part) and the safe-zone sheet (nothing in top 210, bottom 420, right 140, left 60 px; captions inside 1250-1450 unless a layer moved them). Numbers cannot tell you the muscle is on the wrong spot or an Arabic word is mangled.

Report measured and seen separately. A failure means fix `reel.json`, re-run `deliver.py` (outputs `_v2`), and QA again.
