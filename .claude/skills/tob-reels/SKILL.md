---
name: tob-reels
description: Edit TripleOneBars (TOB) gym coach reels in the Jeff Nippard Shorts style, end to end - technique breakdown, myth-busting, quiz, transformation, level breakdown, Ladies Only promo, class announcement, athlete interview, science fact and lead gen reels; captions in Egyptian Arabic mixed with English; muscle highlights (on-body or anatomy figure); depth-sandwich titles; SFX and mix; two 1080x1920 masters. Use for any request to cut, caption or render a TOB coach video.
---

# tob-reels

Turns filmed coach footage plus a transcript into a finished 9:16 reel (hook at frame 0, captions, muscles, graphics, SFX, −14 LUFS) in the Jeff Nippard Shorts style.

**Status: unproven on real TOB footage.** Every stage passes synthetic tests; the first real CFC clip is the proof. Say so when delivering the first reels, and report anything that misbehaves.

## Rules that never bend
- **Ask, never guess.** Footage, transcript, coach, format, claims, offer, DM keyword and music are the user's. Ask for every missing one in a single message.
- Coaches: Bebo, Sameh (male); Farah, Rowaida, Donia (female); sometimes athletes. **Female coaches and every Ladies Only reel get the anatomy figure only, never on-body.**
- Language: Egyptian Arabic mixed with English. The user supplies the transcript; run Whisper large-v3 only when the user asks.
- Levels are always English: `WARRIORS`, `SPARTANS`, `LEGENDS`. CTA = "DM `<keyword>` on Instagram", handle `@tripleonebars`, one keyword per reel.
- TOB colours and fonts only (glow is fine, in those colours). Details: [references/motion-graphics.md](references/motion-graphics.md).
- Media lives under `TOB_MEDIA` (default `~/video-research/tob-reels/<name>/`, i.e. `C:\Users\<you>\video-research\tob-reels\<name>\` on Windows), never in the repo; source footage is never overwritten. `reel.json` lives in `projects/<name>/`.

## Setup (once per machine)
Interpreter `$PY`: `vendor/.venvs/track/bin/python` (macOS/Linux) or `vendor\.venvs\track\Scripts\python.exe` (Windows); install with `bash scripts/install-ml.sh tobreels` (macOS Apple Silicon: `brew install python@3.12 node ffmpeg-full` and put `$(brew --prefix ffmpeg-full)/bin` first on PATH (plain `ffmpeg` lacks `zscale`), see PLAYBOOK "macOS (Apple Silicon)"). Media paths in `reel.json` may start with `${TOB_MEDIA}/` or `~`. Engine deps: `npm install` in `.claude/skills/tob-reels/engine` (Chrome: `TOB_CHROME`, else the system Google Chrome, else Playwright's Chromium via `npx playwright install chromium`; the render logs which one). Mattes use the roto venv (`TOB_ROTO_PY` to override; `bin/python` on macOS, `Scripts\python.exe` on Windows). **The install also downloads the SFX** listed in `assets/sfx/manifest.json` to `TOB_MEDIA/sfx/` (`$PY .claude/skills/tob-reels/scripts/sfx_kit.py sync` re-downloads any that are missing; `sfx_kit.py fetch` is only for replacing the sound set; see [references/sfx.md](references/sfx.md)). All commands below are run from the repo root; `S=.claude/skills/tob-reels/scripts`.

## Steps
1. **Intake.** Pick the format ([references/formats.md](references/formats.md) lists the 10), copy `templates/<format>.json` to `projects/<name>/reel.json`, ask every `intake` question plus every message `validate.py` prints, in one message, fill the answers, delete `intake`. For `science-fact` and `myth-busting` also find each claim in a primary source (PubMed or the journal), fill `{author, year, journal}`, and list them for the coach to confirm. Hook ideas: [references/hooks.md](references/hooks.md).
   Done when `$PY $S/validate.py projects/<name>/reel.json` prints nothing **and** the coach has confirmed the claims.
2. **Shot list**, if the footage is not filmed yet: `$PY $S/storyboard.py shotlist <format> --name <name>` writes `projects/<name>/shotlist.md`; hand it to the coach ([references/shooting.md](references/shooting.md)). Done when the user has the file; return at step 3 once footage exists.
3. **Captions** from the user's transcript: `$PY $S/captions.py <transcript> --kind srt|words|text --out <TOB_MEDIA>/<name>/work/captions.json`. A `text` transcript needs `--audio` and `--allow-whisper`, and only when the user asked for Whisper. Done when it prints `N phrases` and you have read the phrases against the transcript ([references/captions.md](references/captions.md)).
4. **Prep** plate and cut-outs: `$PY $S/prep.py projects/<name>/reel.json`. Done when `work/plate` holds `round(duration × 30)` frames and `work/cut` exists for every `plate.cutout_ranges` ([references/rotoscoping.md](references/rotoscoping.md)).
5. **Muscles.** On-body only for Bebo/Sameh on upright front or ¾ shots, for quads, biceps, front-delts, chest, lats; everything else is `figure` ([references/muscles.md](references/muscles.md)). For `body` beats run `$PY $S/muscles_track.py projects/<name>/reel.json`. Done when every body beat has `work/muscles/<muscle>_<in>.json` and you have listed which beats fell back to the figure.
6. **Tracking**, only when the reel has `tracks` (a label pinned to a wall or floor): `$PY $S/track_plane.py projects/<name>/reel.json [--id ID]`. Done when each track has `work/tracks/<id>.json` with `ok` frames covering its range.
7. **Storyboard board.** `$PY $S/storyboard.py board projects/<name>/reel.json`, open `TOB_MEDIA/<name>/storyboard/index.html`, show the user ([references/storyboard.md](references/storyboard.md)). Done when the user has approved the board in words; no render before that.
8. **Render and mix** (one command, validates first): `$PY $S/deliver.py projects/<name>/reel.json`. Writes `TOB_MEDIA/<name>/out/<name>.mp4` (with music) and `<name>_no-music.mp4`; a re-run appends `_v2`, `_v3`. Done when both files exist ([references/music.md](references/music.md), [references/sfx.md](references/sfx.md)).
9. **QA.** `$PY $S/qa.py <master.mp4> --reel projects/<name>/reel.json`, then **look at** `<stem>_contact.png` and `<stem>_safezone.png` ([references/qa.md](references/qa.md)). Done when every numeric check passes and you have viewed both sheets and the palette report.
10. **Deliver** both masters. Report what was **measured** (loudness, true peak, frame count, palette) versus what you **heard or saw**, the muscle fallbacks, and the "unproven on real TOB footage" label.

## Known limits (say them, don't hide them)
- On-body muscles: upright front/¾ shots only; back views, handstands, levers and flags fall back to the figure (guard + `work/fallbacks.json`); on-body templates exist only for quads, biceps, front-delts, chest, lats.
- Arabic muscle names in `assets/muscles.json` need coach confirmation.
- Tesseract's person matte and denoiser are blocked on the corporate network: use `matte.py`/rembg mattes and `--no-denoise` ([references/tesseract.md](references/tesseract.md)).
- Licence: Tesseract (optional, premium 3D only) is free under US$1M revenue.
