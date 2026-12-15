# Editing: agent instructions

This repository is a video-editing workspace with a pinned toolkit of 11 upstream repos.

## Before any video task
- Read `PLAYBOOK.md`: §1 says what can run in the current environment (cloud containers have no GPU;
  model hosts are reachable only on the "Editing" cloud environment), §2 maps the request to a tool,
  §4 has exact commands.
- Tools live in `vendor/<name>/` at the commits in `tools/repos.tsv`. The SessionStart hook installs them;
  if `vendor/` is missing, run `scripts/bootstrap.sh`.
- `rea-video` and (in cloud sessions) `raea` are on PATH via the hook; otherwise use
  `vendor/.venvs/rea-video/bin/rea-video` and `~/.local/bin/raea`.
- MMAudio and ACE-Step are installed on demand: `scripts/install-ml.sh mmaudio|acestep`. Both run on CPU here,
  slowly (PLAYBOOK §4.8–4.9). Wrapper scripts: `scripts/matte.py` (background removal), `scripts/music.py`
  (music bed; needs ~14 GB RAM on CPU).
- Egyptian Arabic transcripts: Deepgram nova-3 `language=ar-EG` is the most accurate (network secret already set).
  Offline: `scripts/install-ml.sh asr`, then `vendor/.venvs/asr/bin/python scripts/transcribe.py` (default `egy`,
  verbatim with Latin English words, for rough-cut and captions; `--model large` for a tidier transcript).
  Benchmark and commands: PLAYBOOK §4.12.
- Skills in `.claude/skills/`: rough-cut, b-roll, storyboard, motion-graphics, rea-video, raea, openscreen-*,
  and the house skill pixel-style (written here, not vendored).

## Design system: TripleOneBars (all motion graphics)
- Every motion graphic, title, caption, lower third, end card and on-screen text uses the TripleOneBars design
  system in `design/tripleonebars/` (README for rules, `tokens.json`/`tokens.css`, bundled fonts). It overrides
  each skill's and plugin's default look and any Video Manifest style. Use another look only if the user says
  the video is for a client or another brand.
- For TripleOneBars talking-head reels, prefer the `t1motion` skill when it is listed; it has the look built in.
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
- Look at frames (and check audio sync) before saying an edit is done. Never describe a render that didn't run.
- If a tool can't run here, say so and name the fallback from PLAYBOOK.md (often the ChatCut MCP).
- Don't edit files under `.claude/skills/` by hand: change pins in `tools/repos.tsv` and run
  `scripts/update-tools.sh` or `scripts/sync-skills.sh`.
  Exception: `.claude/skills/pixel-style/` is a house skill with no upstream; edit it directly.
