# Brief for the Neon reverse-engineering agents (shared by all three)

You are reverse-engineering how top fitness/sports YouTube Shorts are EDITED: cuts, hooks, captions, motion
graphics, rotoscoping/compositing, camera moves, transitions, sound. Another model will aggregate your cards,
so follow the formats exactly and put evidence (timestamps, frames) behind every claim. Where you are unsure,
say "unsure" and why. Never invent numbers.

## Environment (Windows 11, PowerShell 5)
- Repo (working dir): `C:\Users\p001067m\OneDrive - Parsons Corp\Desktop\Opencode\Editing Repo`.
- Videos: `C:\Users\p001067m\video-research\shorts-fitness\videos\<id>.mp4` (+ `<id>.info.json` with title,
  description, tags). Metadata for all: `docs/research/shorts-fitness-sports/manifest.csv`.
- rea-video CLI: `vendor\.venvs\rea-video\Scripts\rea-video.exe`. Set `$env:PYTHONUTF8="1"; $env:PYTHONIOENCODING="utf-8"`
  first. Its skill (in Chinese; read it): `.claude/skills/rea-video/SKILL.md`, plus `references/review.md`
  and `references/taxonomy.md`. There is NO VLM configured: **you are the VLM** — look at the images yourself
  with your file-read tool.
- rea-video output per video: `C:\Users\p001067m\video-research\shorts-fitness\rea\<id>\` (outside the repo).
- PowerShell 5 wraps native stderr as errors and may report exit code 1 on success: judge by the output and
  files. Transient `0xC0000142` / `WinError 10013` errors happen on this laptop: retry once.
- `decompose` takes ~5 min for a 54 s Short (CPU). Run it in the foreground with a long timeout (20 min).
  Three agents run in parallel on this machine; do not start more than one decompose at a time yourself.
- OCR works with the built-in model (the English OCR model can't be downloaded here; the default one reads
  Latin text fine). Hugging Face and modelscope are blocked: don't try them.
- Hard rules: never run `remake-run`, `capsule*`, `pdf`, or anything paid / uploading; don't configure a VLM;
  don't edit any existing repo file; don't git commit; only write the files listed under Outputs.

## Image budget (hard limit: requests over the size limit fail with HTTP 413 and lose all your work)
- View **at most 12 images per video**, each at most **1280 px on its LONGEST side** (width AND height) and
  at most **250 KB**, and keep the **total under 2.5 MB** per video. Tall grids are the usual cause of HTTP 413:
  split them into several ≤1280×1280 sheets. Add `-q:v 6` to every ffmpeg JPEG you make and check sizes before
  opening (`Get-Item <file> | Select Length`). Prefer the contact sheets rea-video already made
  (`storyboard.jpg`, `shots\shot_XXX.jpg`) only if they meet these limits; otherwise make a smaller copy with
  `ffmpeg -v error -i <in> -vf "scale='min(1280,iw)':'min(1280,ih)':force_original_aspect_ratio=decrease" -q:v 6 <out>`.
- Never open `rea-video tiles` output directly (it is 1920 px wide). Make your own small sheets with ffmpeg:
  `ffmpeg -v error -ss 0 -t 3 -i "<video>" -vf "fps=5,scale=160:-1,tile=8x2" -q:v 6 -frames:v 1 "<rea dir>\hook.jpg"`
  (15 frames of 0–3 s in one 1280×569 image). Same pattern for any other window (`-ss`, `-t`, `fps`).
  For one detail frame: `ffmpeg -v error -ss <t> -i "<video>" -frames:v 1 -vf scale=540:-1 -q:v 6 "<rea dir>\f_<t>.jpg"`.
- Don't read `review_tasks.json` whole (often 50–80 KB): read its `instructions` and the entries you need.
- Write your notes to the card files as you go, so nothing is lost if a request fails.

## Per video
1. If `rea\<id>\breakdown.json` already exists, skip decompose. Otherwise:
   `& $R decompose "<video>" -o "<rea dir>" --lang en`
2. Read `<rea dir>\VIDEO.md`, then `video\timeline.md`, `video\packaging.md`, `video\rhythm.md` (not breakdown.json).
   Look at `storyboard.jpg`, `audio.png`, every `shots\shot_XXX.jpg`, and `packaging\*.jpg` if present.
3. Look closely yourself (this is the most important step), within the image budget above:
   - the hook: the 0–3 s sheet described above;
   - any moment with captions, graphics, a cut or transition you need to understand: another small sheet with a
     narrow window (`fps=10`–`20`);
   - rotoscoping/compositing: check whether text or graphics pass BEHIND the subject, whether the subject is
     cut out (outline, sticker, background swap, cloned subject), masks, green screen. Look at frames where
     text overlaps a person;
   - captions: style (word-by-word / phrase / karaoke highlight), words per group, vertical position (pixel
     band on the 1920 px frame), case, font look, colours, stroke/box/shadow, in/out animation;
   - camera: punch-in zooms (digital), speed ramps, slow motion, freeze frames, reverse, shake, whip pans.
   - audio: from `audio.png`, the stems and the summary; say what you can and can't know without listening.
4. `& $R review "<rea dir>"`, fill `review_answers.json` per its instructions (label_probs, evidence,
   description, narrative, story, overlay_text, packaging corrections), then
   `& $R apply-review "<rea dir>" --by gemini-4-neon` and `& $R summary "<rea dir>\breakdown.json"`.
5. Write the two output files for the video (below).

## Outputs (repo, per video) — `docs/research/shorts-fitness-sports/cards/`
File names: `<rank two digits>-<id>.md` and `<rank two digits>-<id>.json` (rank from manifest.csv).
All videos in this run are Jeff Nippard's. A finished card for format reference only (don't copy its
conclusions; judge each video on its own frames): `cards/03-1mGXae-LCiM.md` / `.json`.
Long Shorts (over 90 s) may use up to 16 images.

### Markdown card (`.md`) — these headings, in this order
```
# <rank>. <title> — <channel>
<url> · <views> views · <subscribers> subs · <duration> s · <sub-niche> · format: <talking-head tips | exercise demo | challenge | sports highlight/skill | tutorial | transformation | skit | other>

**Why it works (one line):** …

## Hook (0–3 s)
## Structure (beats with timestamps)
## Editing rhythm
## Captions and on-screen text
## Motion graphics
## Rotoscoping / compositing
## Camera
## Transitions
## Colour and look
## Sound (voice, music, SFX, beat sync)
## Ending / loop / CTA
## How we'd rebuild it with this repo
(name the repo tools: rough-cut, scripts/matte.py, scripts/roto.py, HyperFrames captions, b-roll, ACE-Step,
pixel-style, ffmpeg recipes in PLAYBOOK §0/§4.7 — and what we can't do here)
## rea-video vs. my review
(where the tool was wrong or unsure and what you concluded, with the evidence)
## Confidence and open questions
```

### JSON (`.json`) — exactly these keys (use null when unknown, never guess)
```json
{
  "id": "", "rank": 0, "duration_s": 0, "format": "",
  "shots": 0, "cuts_per_min": 0, "avg_shot_s": 0, "first_cut_s": null, "first_text_s": null,
  "hook": {"type": "", "first_frame": "", "technique": ""},
  "captions": {"present": false, "style": null, "words_per_group": null, "position_y_px": null,
               "case": null, "font_look": null, "colors": null, "highlight": null,
               "box_or_stroke": null, "animation": null},
  "text_overlays_count": 0,
  "motion_graphics": [{"t": 0, "type": "", "desc": ""}],
  "rotoscoping": {"text_behind_subject": false, "subject_cutout": false, "background_replace": false,
                  "other": null, "evidence_t": []},
  "camera": {"setup": "", "punch_in_zooms": 0, "speed_ramps": 0, "slow_motion": false,
             "freeze_frames": 0, "other": null},
  "transitions": [{"type": "", "count": 0}],
  "grade": "",
  "voice": {"type": "", "notes": null},
  "music": {"present": null, "genre": null, "bpm_est": null, "beat_synced_cuts": null},
  "sfx": {"count": null, "types": []},
  "ending": {"loops_to_start": null, "cta": null},
  "remake_tools": [],
  "rea_video_corrections": [],
  "confidence": "high|medium|low",
  "notes": ""
}
```

## Return
For each of your videos: one line (rank, id, format, the single most distinctive editing technique), then
anything that failed or that you could not determine, and the paths of the files you wrote.
