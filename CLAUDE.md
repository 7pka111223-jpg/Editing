# Editing: agent instructions

This repository is a video-editing workspace for short-form vertical video (TikTok / Instagram Reels), with a
pinned toolkit of 20 upstream repos (`tools/repos.tsv`).

## Default Drop-In Editing Mode (Videos + SRT → Start Immediately)
When the user attaches or points to **video file(s)** (cut talking-head clip + optional B-roll) and an **SRT file**
without specifying otherwise, **start editing immediately**—do not pause to ask style/spec/intake questions. Ask only
if a file is missing/broken or an unconfirmed fact (price, offer, `@handle`) would otherwise be invented.

Default output = **2 finished 1080×1920 30 fps CFR masters** saved alongside the SRT/source (unless another path is
given), plus `SOURCES.md` (full proven recipe in `PLAYBOOK.md` §3.G):
1. **`<Name>_JeffNippard_TOB.mp4`** — Jeff Nippard × TripleOneBars style: RVM depth-sandwich typography behind the
   speaker (`scripts/matte.py --downsample 0.35`), Frame 0 visual/text/sound hook, calm plain outlined phrase captions
   placed dynamically in empty space (no box/pill, no karaoke), subtle `1.10×–1.16×` punch-ins, freeze-frame callouts,
   evidence charts/HUDs (or 3D floating screens from `T1Transfer` for app reels), quieter Openverse music bed
   (~`-19 dB` under voice, ducked).
2. **`<Name>_TripleOneBars.mp4`** — Normal TripleOneBars style: high-impact Frame 0 visual/text/sound hook
   → flash-bloom into speaker, signature gliding `#E10600` square (`0–4 px`) word-highlight captions at `y = 1362 px`
   (`max-width: 760 px` centered), architectural red wipes, one Hero Red-Field moment per reel (caption highlight flips
   to Onyx so "one red thing per frame" holds), punchier beat-synced Openverse music bed (~`-16 dB` under voice, ducked).

Both versions include by default:
1. **Motion graphics** (cards, callouts, charts/HUDs, 3D app screens when relevant, CTA card)
2. **Trendy visual, text, and sound hook** (Frame 0–2.5 s, if needed)
3. **Word-synced bilingual captions** (Arabic Cairo 900 + English Bebas Neue, reconciled against offline dual-pass ASR
   `egy-codeswitch-turbo-ct2` to fix SRT drift and trim trailing off-camera speech)
4. **Transitions** (color-matched B-roll cuts, red wipes, flash-blooms, subtle punch-ins)
5. **SFX** (verified Openverse CC0/CC-BY aligned to visual transients)
6. **Background music** (commercial+modification-safe Openverse CC0/CC-BY/CC-BY-SA, EQ vocal pocket, ducked, credited)
7. **Overlays if needed** (RVM depth-sandwich text, B-roll cutaways, freeze-frame callouts, 3D mockups, `nowrap` badges)
8. **Instagram Reels safe zone** (`1080×1920`, `30 fps CFR`, all graphics/captions inside `y = 210..1500` and
   `x = 60..940` lower half, verified visually with keep-out boxes)

*Exception:* If the user provides **app screen-recording videos + English voiceover SRTs**, generate offline Kokoro-82M
voiceover (`am_fenrir` in `vendor/lemo-opuscar/.venv`), sync to 2 fps UI transitions, keep video lossless (`-c:v copy`),
smoothly duck any existing audio bed (~6 dB), and verify post-mix word timing (`PLAYBOOK.md` §3.G).

## Before any video task
- Read `PLAYBOOK.md`: §0 is the reel delivery spec (1080×1920, 30 fps, −14 LUFS, safe zones, final encode, QA),
  §1 says what can run in the current environment (cloud containers have no GPU; model hosts are reachable
  only on the "Editing" cloud environment; the Windows laptop has a GPU but Hugging Face is blocked there),
  §2 maps the request to a tool, §3 has the reel pipelines, §4 has exact commands.
- Tools live in `vendor/<name>/` at the commits in `tools/repos.tsv`. The SessionStart hook installs them;
  if `vendor/` is missing, run `scripts/bootstrap.sh` (Windows: with Git Bash).
- `rea-video`, `yt-dlp`, `agent-reach`, and (in cloud sessions) `raea` are on PATH via the hook; otherwise use
  `vendor/.venvs/<tool>/bin/<tool>` (Windows: `vendor\.venvs\<tool>\Scripts\<tool>.exe`) and `~/.local/bin/raea`.
- Heavy models install on demand: `scripts/install-ml.sh mmaudio|acestep|asr|roto` (PLAYBOOK §4.7–4.9).
  Wrapper scripts: `scripts/matte.py` (cut out people, RVM), `scripts/roto.py` (cut out any object from
  points/box, SAM 2.1), `scripts/music.py` (music bed; needs ~14 GB RAM on CPU).
- Rotoscoping: people → `matte.py`; anything else → `roto.py --grid` first, look, then prompt; stills → rembg.
  Look at the `--check` contact sheet before compositing (PLAYBOOK §4.7).
- Egyptian Arabic transcripts: Deepgram nova-3 `language=ar-EG` is the most accurate (network secret already set).
  Offline: `scripts/install-ml.sh asr`, then `vendor/.venvs/asr/bin/python scripts/transcribe.py` (default `egy`,
  verbatim with Latin English words, for rough-cut and captions; `--model large` for a tidier transcript).
  Benchmark and commands: PLAYBOOK §4.12.
- Skills in `.claude/skills/`: rough-cut, b-roll, storyboard, motion-graphics, rea-video, raea, openscreen-*,
  lemo-opuscar, tesseract-*, hyperframes (+ figma, media-use, slideshow, style-sampling, reverse-any-video,
  remotion-to-hyperframes), remotion-*, animate, agent-reach, and the house skill pixel-style (written here, not vendored).

## Design system: TripleOneBars (all motion graphics)
- Every motion graphic, title, caption, lower third, end card and on-screen text uses the TripleOneBars design
  system in `design/tripleonebars/` (README for rules, `tokens.json`/`tokens.css`, bundled fonts). It overrides
  each skill's and plugin's default look and any Video Manifest style. Use another look only if the user says
  the video is for a client or another brand.
- For TripleOneBars talking-head reels, prefer the `t1motion` skill when it is listed; it has the look built in.
  It is an account skill, not in this repo: when it isn't listed, build captions and graphics in HyperFrames
  with `tokens.css` (PLAYBOOK §3.A step 6). The README's "Applying it per tool" table lists each engine's
  off-brand defaults (bouncy caption presets, pills, glows, 24 fps, rounded caption boxes) and their fixes.
- **TOB coach reels default to the `tob-reels` house skill** (`.claude/skills/tob-reels`, PLAYBOOK §3.F, §4.21); use `t1motion` only when the user names it. For this kit glows are allowed, in TOB colours only.
- Styles chosen by name in `animate` or `lemo-opuscar` keep their own look; TripleOneBars applies there only if
  the user asks for a TOB version.
- Plugins: ChatCut has the saved Design Style "TripleOneBars" (`d01c0f76f0`): apply it to the project before
  making MGs or captions. HyperFrames `compose` has no brand slot: pass `designSource: "tripleonebars"` and
  spell out the colours, fonts and banned list in the prompt.
- Render one still and check it against the README before rendering the full animation.

## Overrides for the ContentAgent skills (rough-cut, b-roll, storyboard, motion-graphics)
These instructions take precedence over their `references/before-you-start.md`:
- Skip step 1 (the `~/.contentagent/scripts/update.sh` update check): there is no ContentAgent install.
- b-roll: no stock API keys are set, so skip `stock.py`. Find clips with ChatCut `search_stock_media`, download
  them with `curl` into `broll/`, credit them in `broll/SOURCES.md`, then run the skill's `assemble.py` (PLAYBOOK §4.2).
- Content OS is not available: work in standalone mode (`references/standalone.md`) without asking to
  connect it each time. If no Video Manifest exists, use the TripleOneBars design system (above) instead of asking for a style.

## Rules
- Never overwrite source media; write outputs to new paths, and keep media out of git.
- Every reel meets PLAYBOOK §0, whatever an engine defaults to (several default to 16:9 or 24 fps).
- Look at frames (and check audio sync) before saying an edit is done. Never describe a render that didn't run.
- If a tool can't run here, say so and name the fallback from PLAYBOOK.md (often the ChatCut MCP).
- Don't edit files under `.claude/skills/` by hand: change pins in `tools/repos.tsv` and run
  `scripts/update-tools.sh` or `scripts/sync-skills.sh`.
  Exception: `.claude/skills/pixel-style/` is a house skill with no upstream; edit it directly.
