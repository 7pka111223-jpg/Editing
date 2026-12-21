# Editing

Video-editing workspace for AI coding agents (Claude Code, OpenCode), tuned for **short-form vertical video:
TikTok and Instagram Reels**. It pins 20 upstream repos, ships their agent skills, and documents what runs where.

**Agents: read [PLAYBOOK.md](PLAYBOOK.md) before any video task.**
- **§0** is the delivery spec every reel meets: 1080×1920, 30 fps, −14 LUFS, safe zones, final encode, QA.
- **§1** says what runs in the cloud container vs. the Windows laptop.
- **§2** maps a request to a tool.
- **§3** holds the pipelines.
- **§4** has one card per tool.

House rules for agents are in [CLAUDE.md](CLAUDE.md); every graphic uses the
[TripleOneBars design system](design/tripleonebars/README.md) unless the user says otherwise.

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

## Layout

- `tools/repos.tsv`: pinned upstream repos.
  - `scripts/bootstrap.sh` clones them into `vendor/` and installs the light CLIs (rea-video, yt-dlp, agent-reach) into `vendor/.venvs/`.
  - It runs at session start; `--global` also links the skills into `~/.claude/skills`.
- `scripts/install-ml.sh mmaudio|acestep|asr|roto|tobreels` installs the heavy models on demand (CUDA, CPU or Apple-Silicon MPS PyTorch).
- macOS (Apple Silicon, tested target Mac mini M4 24 GB; verified only by the manual `macos-install` GitHub workflow): `brew install python@3.12 node ffmpeg git`, install Google Chrome (or `npx playwright install chromium` in `.claude/skills/tob-reels/engine`), then `bash scripts/bootstrap.sh` and `bash scripts/install-ml.sh tobreels` (or `roto`, `asr`, ...). SAM 2 uses MPS, faster-whisper and MediaPipe run on CPU; raea and Tesseract use their own macOS installers. Details: PLAYBOOK §1, "macOS (Apple Silicon) setup".
- `.claude/skills/`: agent skills copied from those repos by `scripts/sync-skills.sh`, committed so they load in every session. `pixel-style` is a house skill.
- Wrapper scripts:
  - `scripts/matte.py`: person matting (RVM).
  - `scripts/roto.py`: any-object rotoscoping (SAM 2.1).
  - `scripts/music.py`: music bed (ACE-Step).
  - `scripts/transcribe.py`: Egyptian Arabic speech-to-text.
- `docs/research/`: sourced research notes (e.g. [rotoscoping tools](docs/research/rotoscoping-tools.md)).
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

## Licences that need a decision before client or monetised work

| Tool | Condition |
|---|---|
| Tesseract | businesses with ≥ US$1M revenue need a separate agreement |
| Remotion | teams of more than 3 need a company licence |
| MMAudio weights, MatAnyone | non-commercial only |
| rembg's default `bria-rmbg` model | paid; always pass `-m birefnet-…` |
| lemo-opuscar docs | CC BY-NC; the films you make are yours |
| RobustVideoMatting | GPL-3.0 if redistributed as software; outputs are yours |
