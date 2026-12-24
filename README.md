# Editing

Video-editing workspace for AI coding agents (Claude Code, OpenCode), tuned for **short-form vertical video:
TikTok and Instagram Reels**. It pins 20 upstream repos, ships their agent skills, and documents what runs where.

**Agents: read [PLAYBOOK.md](PLAYBOOK.md) before any video task.**
- **§0** is the delivery spec every reel meets: 1080×1920, 30 fps, −14 LUFS, safe zones, final encode, QA.
- **§1** says what runs in the cloud container, on the Windows laptop and on a Mac.
- **§2** maps a request to a tool.
- **§3** holds the pipelines.
- **§4** has one card per tool.

House rules for agents are in [CLAUDE.md](CLAUDE.md) (mirrored in [AGENTS.md](AGENTS.md)); every graphic uses the
[TripleOneBars design system](design/tripleonebars/README.md) unless the user says otherwise.

**Default drop-in workflow ([PLAYBOOK.md §3.G](PLAYBOOK.md)):** attaching video(s) + an SRT file starts editing
immediately into **2 finished 1080×1920 30 fps Instagram Reels** — **Jeff Nippard × TripleOneBars** and **Normal
TripleOneBars** — complete with motion graphics, trendy visual/text/sound hooks, word-synced bilingual captions,
transitions, Openverse SFX & background music, overlays, and safe-zone QA.

## Make a reel: which tool for which job

| Job | Tool | Where |
|---|---|---|
| Transcript with word times | Deepgram nova-3 (`ar-EG` for Egyptian Arabic) · `scripts/transcribe.py` offline | PLAYBOOK §4.12 |
| Cut silences and bad takes | `rough-cut` skill | §4.1 |
| Captions and motion graphics | `t1motion` (account skill, if listed) · **HyperFrames** · `pixel-style` · Remotion · raea | §3.A, §4.16 |
| TripleOneBars coach reel, Jeff Nippard Shorts style | **`tob-reels`** house skill | §3.F, §4.21 |
| Cut a person out (text behind the speaker, background swap) | **RobustVideoMatting** `scripts/matte.py` | §4.7a |
| Cut out any object, or one person of several | **SAM 2.1** `scripts/roto.py` (points or box) | §4.7b |
| Still cutouts (thumbnails, stickers) | **rembg** | §4.7c |
| Stock b-roll | `b-roll` skill | §4.2 |
| Music bed / sound effects | ACE-Step `scripts/music.py` · Openverse CC0 · MMAudio (non-commercial) | §4.8–4.9 |
| Faceless explainer in an illustrated style | `animate` · `lemo-opuscar` (99 styles) | §3.C, §4.14, §4.18 |
| Editable `.tsrct` projects, DAW audio, 3D | Tesseract (licence check first) | §4.15 |
| How was this reel made? remake it | `rea-video` · `yt-dlp` to download | §3.B, §4.5, §4.19 |
| Research posts, comments, transcripts | `agent-reach` (no TikTok channel) | §4.20 |
| Screen-recording demo | OpenScreen (desktop app) | §3.E, §4.10 |

A finished example lives in [`projects/ladies-only/`](projects/ladies-only/): an Egyptian-Arabic talking-head reel
with RVM rotoscoping, word-highlight captions, Openverse SFX and an ACE-Step bed. Its sources are kept in git;
its media is not.

[`projects/tob-demo/`](projects/tob-demo/) and [`projects/tob-demo-level/`](projects/tob-demo-level/) are the
`tob-reels` demo reels (technique breakdown and level breakdown): `reel.json`, the Arabic SRT and a `board.md` of
what QA measured. Their footage stays under `TOB_MEDIA`, outside git.

## Get started

Clone the repo (`main` is the default branch):

```bash
git clone https://github.com/7pka111223-jpg/Editing.git
cd Editing
bash scripts/bootstrap.sh            # pinned repos + light CLIs; also runs at session start
bash scripts/install-ml.sh tobreels  # tob-reels kit: Python venv, engine npm install, pose model
```

Then install only the heavy models you need: `bash scripts/install-ml.sh roto|asr|acestep|mmaudio`.

- **Windows:** run the `.sh` scripts in Git Bash. Needs Python 3.12, Node 24, ffmpeg and Google Chrome.
- **macOS (Apple Silicon):** first `brew install python@3.12 node ffmpeg-full git`, add
  `export PATH="$(brew --prefix ffmpeg-full)/bin:$PATH"` to `~/.zprofile` (the plain `ffmpeg` formula lacks the
  `zscale` filter that iPhone colour conversion needs), and install Google Chrome (or run
  `npx playwright install chromium` in `.claude/skills/tob-reels/engine`). Then run the same two commands.

`install-ml.sh tobreels` also downloads the 18 credited CC0/CC-BY sound effects listed in
`.claude/skills/tob-reels/assets/sfx/manifest.json` into `TOB_MEDIA/sfx/` (outside git), re-checking each licence.
Re-running it fills in any that are missing. If the network drops, it prints the command to retry:
`<venv python> .claude/skills/tob-reels/scripts/sfx_kit.py sync`.

## Layout

- `tools/repos.tsv`: pinned upstream repos.
  - `scripts/bootstrap.sh` clones them into `vendor/` and installs the light CLIs (rea-video, yt-dlp, agent-reach) into `vendor/.venvs/`.
  - It runs at session start; `--global` also links the skills into `~/.claude/skills`.
- `scripts/install-ml.sh mmaudio|acestep|asr|roto|tobreels` installs the heavy models on demand (CUDA, CPU or Apple-Silicon MPS PyTorch).
- `.claude/skills/`: agent skills copied from those repos by `scripts/sync-skills.sh`, committed so they load in every session.
  - House skills, edited by hand: `pixel-style` and `tob-reels`.
  - `tob-reels` is the default for TripleOneBars coach reels. It holds its own engine (Playwright + three.js),
    scripts, format templates, anatomy assets and tests. Start at
    [`.claude/skills/tob-reels/SKILL.md`](.claude/skills/tob-reels/SKILL.md).
- Wrapper scripts:
  - `scripts/matte.py`: person matting (RVM).
  - `scripts/roto.py`: any-object rotoscoping (SAM 2.1).
  - `scripts/music.py`: music bed (ACE-Step).
  - `scripts/transcribe.py`: Egyptian Arabic speech-to-text.
- `docs/research/`: sourced research notes (e.g. [rotoscoping tools](docs/research/rotoscoping-tools.md),
  [Jeff Nippard editing report](docs/research/shorts-fitness-sports/jeff-nippard-editing-report.md),
  [motion-graphics tool tests](docs/research/mg-tools/)).
- `docs/superpowers/`: design spec and build plan for `tob-reels`.
- `.github/workflows/macos-install.yml`: a manual (Run workflow) check that installs the `tobreels` kit on an Apple
  Silicon runner and runs its tests.
- `design/tripleonebars/`: brand tokens, fonts, per-tool application rules.
- `projects/<name>/`: one folder per video. Sources go in git; media (`*.mp4`, `*.mov`, `*.wav`, `*.mp3`) never does.

## Environments

- **Cloud container ("Editing" environment):**
  - No GPU: models run on CPU, raea on software Vulkan.
  - Hugging Face, PyTorch and stock-footage hosts are allow-listed.
  - Deepgram is injected by the proxy.
- **Windows laptop:**
  - NVIDIA RTX 2000 Ada (8 GB).
  - Node 24, Python 3.12, ffmpeg 9.1.
  - Git Bash for the `.sh` scripts.
  - Hugging Face is blocked by the corporate network, so Hub-only models run in the cloud.
- **Mac (Apple Silicon, e.g. Mac mini M4 24 GB):**
  - No NVIDIA GPU: SAM 2.1 runs on MPS; faster-whisper, MediaPipe and RVM run on CPU; ACE-Step on MPS (or its MLX
    backend).
  - raea and Tesseract install with their own macOS installers, not `bootstrap.sh`.
  - Details: PLAYBOOK §1, "macOS (Apple Silicon) setup".

`tob-reels` keeps all media under `TOB_MEDIA`, default `~/video-research/tob-reels` on every platform.

## Licences that need a decision before client or monetised work

| Tool | Condition |
|---|---|
| Tesseract | businesses with ≥ US$1M revenue need a separate agreement |
| Remotion | teams of more than 3 need a company licence |
| MMAudio weights, MatAnyone | non-commercial only |
| rembg's default `bria-rmbg` model | paid; always pass `-m birefnet-…` |
| lemo-opuscar docs | CC BY-NC; the films you make are yours |
| RobustVideoMatting | GPL-3.0 if redistributed as software; outputs are yours |

TripleOneBars today (under US$5,000 a year in revenue, 3 co-owners, freelance coaches) is inside Tesseract's free
terms and at Remotion's 3-person limit; a fourth employee would need a Remotion company licence.
