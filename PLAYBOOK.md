# Video Editing Playbook

The agent's field guide to the toolkit installed in this repository: what each tool is, when to reach for
it, when not to, and the exact commands. Read section 1 before promising anything. Most failures come from
running a GPU or desktop tool somewhere it cannot run.

**Making a TikTok / Instagram Reel** (the main job here): §0 is the delivery spec every reel must meet,
§1 says what runs where, **§3.G is the default drop-in two-version pipeline (videos + SRT → start editing immediately)**,
§3.A–F are the other reel pipelines, §4.7 is rotoscoping (cutting a subject out).

- Pinned versions: [`tools/repos.tsv`](tools/repos.tsv)
- Full upstream checkouts: `vendor/<name>/` (git-ignored, recreated by `scripts/bootstrap.sh`)
- Agent skills: `.claude/skills/<name>/` (committed, so they load in every session of this repo)
- Research notes: [`docs/research/`](docs/research/) (e.g. `rotoscoping-tools.md`, with sources; and
  `shorts-fitness-sports/jeff-nippard-editing-report.md`: how 21 top fitness Shorts are edited, reverse-engineered)

---

## 0. Short-form reel spec (TikTok / Instagram Reels): every reel meets this

The tools disagree on canvas, frame rate, safe zones and loudness (several default to 16:9 or 24 fps). This
section wins over any skill's default. Sources: Instagram Help Center "Reel size & aspect ratios"
(help.instagram.com/1038071743007909), TikTok Studio upload help as quoted 2026-12 (its pages refused our
fetch), Meta Ads Guide safe zones; the rest is house practice proven on `projects/ladies-only/`.

**Canvas and file**

| Setting | Value | Why |
|---|---|---|
| Frame | **1080×1920, 9:16**, square pixels | fills both apps; IG accepts 1.91:1–9:16, TikTok min 720×1280 |
| Frame rate | **30 fps CFR** (or the footage's own 25/60, constant) | **IG asks ≥ 30 fps: never deliver 24 fps** (lemo-opuscar and animate default to 24: pass 30) |
| Length | 15–60 s typical; hook in the first 1–2 s, the proposition by 3 s | TikTok's ad guidance: proposition within 3 s, hook developed by 6 s (`tesseract-video/references/ad-hooks.md`) |
| Video | H.264 High, `yuv420p`, BT.709, CRF 18 (`-preset slow`), `+faststart` | plays everywhere; both apps re-encode anyway |
| Audio | AAC-LC 48 kHz stereo 192 kb/s, **−14 LUFS integrated, true peak ≤ −1 dBTP** | the target nearly every skill here uses; music under voice, ducked |
| Frame 0 | a real picture of the hook, never black or a logo | it is the thumbnail and what a scroller sees |
| Sound off | every claim readable without audio (captions burned in) | feeds autoplay muted |

**Safe zones (1080×1920).** The apps' buttons, captions and progress bar cover the edges. Two tiers:

| Tier | Top | Bottom | Right | Left | Use |
|---|---|---|---|---|---|
| **Keep-out (organic posts)** | 210 px | 420 px (nothing below y 1500) | 140 px (x ≤ 940) | 60 px | all text, faces in close-ups, logos, CTAs |
| **Strict (ads, or unsure)** | 270 px | 672 px (nothing below y 1248) | 140 px | 65 px | Meta Ads Guide: 14 % top, 35 % bottom, 6 % sides |

Captions sit with their **bottom edge between y 1250 and 1450** for organic reels (Ladies Only: y 1333–1460),
≤ y 1248 when the reel may run as an ad. Check a still against the keep-out boxes:

```bash
ffmpeg -ss 1.5 -i reel.mp4 -frames:v 1 -vf "drawbox=x=0:y=0:w=1080:h=210:color=red@0.35:t=fill,\
drawbox=x=0:y=1500:w=1080:h=420:color=red@0.35:t=fill,drawbox=x=940:y=0:w=140:h=1920:color=red@0.35:t=fill,\
drawbox=x=0:y=0:w=60:h=1920:color=red@0.35:t=fill,drawbox=x=0:y=1248:w=1080:h=2:color=yellow:t=fill" safe.png
```

Engine checkers do the same: `npx hyperframes check --safe-zone tiktok|reels`, `raea check out.mp4 --shape 9:16
--platform tiktok`, animate's `tools/review.mjs`. Their numbers differ slightly from these; this table wins.

**Final encode** (from any master: ProRes, lossless x264, PNG sequence → mp4):

```bash
ffmpeg -i master.mov -af loudnorm=I=-14:TP=-1:LRA=11:print_format=summary \
  -vf "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p" -c:v libx264 -profile:v high -preset slow -crf 18 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart -n reel.mp4
ffmpeg -i reel.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12    # PowerShell: | Select-Object -Last 12
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name:format=duration -of compact reel.mp4
```

Single-pass `loudnorm` lands within ~1 LU; for an exact level run it twice (measure with `print_format=json`,
then feed `measured_*`). **Exception:** Tesseract's own export is already mixed to target; its skill forbids
re-normalising it with ffmpeg, so only remux.

**Reframing 16:9 → 9:16.** Recompose (re-lay graphics, move the camera) rather than crop when the source is a
graphic. For a centred talking head, a crop is fine: `-vf "crop=ih*9/16:ih,scale=1080:1920"`; shift the crop
`x` to keep the face on the vertical third line.

**Delivery QA (look, don't assume):** frame 0 is the hook; a contact sheet across every cut
(`ffmpeg -i reel.mp4 -vf "fps=2,scale=270:-1,tile=8x4" -frames:v 1 sheet.png`); captions inside the keep-out
boxes and readable muted; one red thing per frame (TripleOneBars); loudness and true peak measured; `ffprobe`
shows 1080×1920, 30 fps, the expected duration. Say what was measured vs. what you could not hear.

---

## 1. What runs where (check this first)

| Tool | Kind | Cloud container (this one) | Local Linux/Windows + NVIDIA GPU | macOS (Apple Silicon) |
|---|---|---|---|---|
| **rough-cut** | skill (ffmpeg + transcript) | ✅ needs a word-timed transcript | ✅ | ✅ |
| **b-roll** (free-b-roll) | skill + 2 scripts | ✅ verified with no keys: ChatCut stock search → `curl` → `assemble.py`; `stock.py` needs keys (none set) | ✅ | ✅ |
| **storyboard** | skill + review web page | ⚠️ `check`/`serve` work; launcher is macOS AppleScript; needs Deepgram key | ⚠️ same | ✅ designed for it |
| **motion-graphics** | router skill (no code) | ✅ routes to HyperFrames/Remotion/etc. | ✅ | ✅ |
| **rea-video** | CLI + skill, CPU | ✅ installed and verified (`rea-video decompose`) | ✅ | ✅ |
| **raea** | GPU render engine + skill | ✅ **CPU via software Vulkan** (installed by the hook, verified, ~32 ms/frame at 720p) | ✅ (Vulkan driver) | ✅ best supported |
| **RobustVideoMatting** | model (people cutout) | ✅ **CPU via `scripts/matte.py`** (ONNX, verified) | ✅ PyTorch/CUDA, real-time | ✅ CoreML / CPU |
| **SAM 2.1** (`scripts/roto.py`) | model (any-object cutout from points/box) | ⚠️ CPU works, slow: trim to the shot (`scripts/install-ml.sh roto`) | ✅ CUDA (verified on the RTX 2000 Ada laptop, §4.7) | ⚠️ CPU/MPS, untested |
| **rembg** (stills) | CLI, ONNX | ✅ CPU (in the `roto` venv) | ✅ | ✅ |
| **MMAudio** | model (video → sound) | ✅ **CPU, slow**: `small_16k` verified, ~2.5 min per ≤8 s clip (mostly model load) | ✅ ~6 GB VRAM | ⚠️ untested upstream |
| **ACE-Step 1.5** | model (text → music) | ✅ **CPU via `scripts/music.py`** (verified: ~47 s per 10–12 s clip + ~15–45 s load; peaks ~13.5 GB RAM) | ✅ ≥4 GB VRAM | ✅ MLX scripts |
| **Egyptian Arabic ASR** (`scripts/transcribe.py`) | local Whisper models, word timestamps | ✅ **CPU**: `egy` ~0.55× real time, `large` ~1.7× (verified) · Deepgram `ar-EG` in the cloud is more accurate | ✅ float16, much faster | ✅ CPU |
| **OpenScreen** | desktop app + MCP + 7 skills | ❌ needs a display and the installed app | ✅ (Linux: X11/PipeWire) | ✅ |
| **gaze-correction-cam** | live webcam tool | ❌ webcam only, no file input | ⚠️ Python source only | ✅ prebuilt app |
| **pixel-style** (house skill) | skill + `pixel_style.py` (ffmpeg + numpy + Pillow) + Resolve guide | ✅ **CPU, verified**: ~0.5 s/frame at 1080×1920 with motion blur ×3; previews in seconds | ✅ | ✅ (Resolve steps untested) |
| **lemo-opuscar** | 99 code film styles + skill | ⚠️ Node 20+, ffmpeg 7+, Python 3.11+, headless Chromium; default 1920×1080 **24 fps**: pass `--size 1080x1920` and 30 fps for reels; ✦ styles need an image generator | ✅ | ✅ |
| **Tesseract** (`tsrct`) | CLI binary + 6 skills | ⚠️ CLI 0.10.0 not installed by bootstrap (GitHub Releases zip, §4.15); Vulkan (lavapipe on CPU); Linux H.264 needs an external ffmpeg | ✅ (Windows bundle unsigned: SmartScreen) | ✅ |
| **HyperFrames** | CLI (`npx hyperframes`) + 9 skills | ✅ Node ≥ 22.19 + ffmpeg + Chrome (`npx hyperframes browser ensure`); default canvas 16:9: init with `--resolution portrait` | ✅ | ✅ |
| **Remotion** | React video framework + 14 skills | ✅ Node; set 1080×1920 on `<Composition>`; whisper-webgpu captions and video-matting need a GPU | ✅ | ✅ |
| **animate** | canvas procedural animation skill | ✅ Node 18+, Playwright Chromium, ffmpeg; intake default 9:16 at **24 fps**: set 30 for Reels | ✅ | ✅ |
| **yt-dlp** | Python CLI | ✅ `vendor/.venvs/yt-dlp` (Unlicense) | ✅ | ✅ |
| **Agent-Reach** | Python CLI + skill | ✅ `vendor/.venvs/agent-reach` (MIT); research only, **no TikTok channel**, Instagram shallow | ✅ | ✅ |

**Cloud environment "Editing"** (personal, linked to this repo; created 2026-12-06). It adds these hosts
to the usual package registries: `raea.io`, `huggingface.co` + its download hosts (`us.aws.cdn.hf.co`,
`cdn-lfs.hf.co`, `cdn-lfs-us-1.hf.co`, and the Xet hosts `cas-bridge.xethub.hf.co`, `cas-server.xethub.hf.co`,
`transfer.xethub.hf.co`), `download.pytorch.org`, `download-r2.pytorch.org`, `media.githubusercontent.com`,
`modelscope.cn`, `www.modelscope.cn`, and the stock-footage file hosts `videos.pexels.com`, `images.pexels.com`,
`cdn.pixabay.com`. Its setup script runs
`scripts/bootstrap.sh`. A session on the **Default** environment has none of these: if model downloads fail
with a proxy 403, check which environment the session is on before debugging the tool. A host still missing
shows up as `403 Forbidden (agent proxy: no rule or network setting allows this host)`; ask the user to
add exactly that host. Never work around the proxy.

**API keys on the "Editing" environment.** Never ask the user to paste a key into chat.

| Key | How it is supplied | How to use it in a cloud session |
|---|---|---|
| Deepgram | ✅ network secret for `api.deepgram.com` (saved 2026-12-06, verified: HTTP 200) | the proxy injects it; send `-H "Authorization: Token proxy-injected"`. There is no `DEEPGRAM_API_KEY` variable: set `DEEPGRAM_API_KEY=proxy-injected` for any command that checks for one |
| Gemini (optional) | not set; the user declined for now. If wanted: network secret for `generativelanguage.googleapis.com`, header `x-goog-api-key` | run rea-video with `GEMINI_API_KEY=proxy-injected` |
| Pexels / Unsplash / Pixabay | **not set, and not needed**: b-roll uses ChatCut's stock search (§4.2). If ever added: environment variables `PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY`, `PIXABAY_API_KEY` (their auth can't be proxy-injected) | `stock.py` reads them directly |

On your own machine, export the same variable names in your shell.

There is **no GPU** in cloud containers. Software Vulkan (Mesa lavapipe) makes raea work; PyTorch models run
on CPU-only wheels (`scripts/install-ml.sh`).

**The user's Windows laptop** (checked 2026-12-20): Windows 11, i7-13850HX, 64 GB RAM, **NVIDIA RTX 2000 Ada
Laptop GPU, 8 GB** (driver 596.71), Node 24, Python 3.12, ffmpeg 9.1, Git Bash at
`%LOCALAPPDATA%\Programs\Git\bin\bash.exe` (not on PATH: run the repo's `.sh` scripts with it). Differences
from the cloud:
- venvs keep executables in `Scripts\` (`vendor\.venvs\roto\Scripts\python.exe`), not `bin/` (macOS/Linux use `bin/`).
- **Hugging Face is blocked by the corporate network** (Parsons app filter, HTTP 503 "Application Blocked").
  GitHub releases, `dl.fbaipublicfiles.com`, PyPI and `download.pytorch.org` work. Anything whose weights come
  only from the Hub (ACE-Step, MMAudio's CLIP, the Arabic ASR models, SAM 3, BEN2, Remotion matting models)
  runs in the cloud session instead. Never route around the filter.
- Installed here: `vendor/` for the 8 newest repos (the older pins are fetched by `bootstrap.sh` when run),
  venvs `yt-dlp`, `agent-reach`, `roto`. Not installed: `tsrct`, `raea`, Playwright Chromium, OpenScreen.
- **Transient launch/network failures** happen on this managed machine: a child process dying with
  `0xC0000142` (3221225794) or Python's `WinError 10013` on a download. Both cleared on a plain retry; retry
  once before debugging. `scripts/roto.py` retries ffmpeg launches by itself. (Windows-only: `0xC0000142` never happens on macOS.)
- PowerShell 5 wraps anything a native tool writes to stderr as `NativeCommandError` and sets exit code 1
  when you redirect `2>&1`; judge success by the tool's own output and files, or run through `cmd /c`.

**macOS (Apple Silicon) setup** (verified 2026-12 on Mac mini M4, 24 GB RAM, external exFAT SSD `/Volumes/HIKSEMI/triple one bar/editing/`):
1. `brew install python@3.12 node ffmpeg-full git`, then source `/Volumes/HIKSEMI/triple one bar/editing/env.sh` (puts `/opt/homebrew/opt/ffmpeg-full/bin` first on `PATH`, sets `TOB_MEDIA`, caches, and `TMPDIR` on the external SSD). The plain `ffmpeg` formula lacks `drawtext` and `zscale`; always invoke `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` (9.1). The system `python3` is 3.9; scripts prefer `python3.12`.
2. Google Chrome at `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` is driven headlessly via `vendor/lemo-opuscar/node_modules/playwright-core` (or `.claude/skills/tob-reels/engine`).
3. `bash scripts/bootstrap.sh`, then `bash scripts/install-ml.sh tobreels|roto|asr|acestep|mmaudio`. For offline English voiceovers, `lemo-opuscar` `voice` tier installs Kokoro-82M (`kokoro-v1.0.onnx` + `voices-v1.0.bin`) into `vendor/lemo-opuscar/.venv`.
4. raea and Tesseract install under `../tools/{raea,tesseract}` (macOS installers, §4.6, §4.15).
- Verified performance on M4 24 GB:
  - **RVM (`scripts/matte.py --downsample 0.35`)**: CPU ONNX (`vendor/models/rvm_mobilenetv3_fp32.onnx`), ~9–10 fps at 1080×1920.
  - **Chromium transparent PNG overlays (`playwright-core` + Google Chrome)**: `--no-sandbox --disable-gpu --disable-dev-shm-usage --allow-file-access-from-files` with 4 parallel pages sequentially → ~45–55 fps at 1080×1920.
  - **Offline Egyptian Arabic + English ASR (`egy-codeswitch-turbo-ct2`)**: CPU int8 via `vendor/.venvs/asr`, fast dual-pass word timestamps.
  - **Offline English TTS (Kokoro-82M `am_fenrir`)**: CPU ONNX via `vendor/lemo-opuscar/.venv`, near real-time.
  - SAM 2.1 on MPS (`roto.py --device auto`, `PYTORCH_ENABLE_MPS_FALLBACK=1`); MediaPipe pose on CPU; ACE-Step on MPS/MLX.
- Media and scratch files stay strictly on `/Volumes/HIKSEMI/triple one bar/editing/` (`TOB_MEDIA=/Volumes/HIKSEMI/triple one bar/editing/tob-reels-media`, `TMPDIR=.../tmp`), never on the internal SSD and never in git.

When a tool cannot run here, the connected **ChatCut** MCP (`mcp__chatcut__*`) covers much of the same
ground in the cloud: timeline edits, captions, `submit_music`, `submit_sound`, `isolate_voice`, stock media.
**HyperFrames** (`mcp__HyperFrames_by_HeyGen__*` or `npx skills add heygen-com/hyperframes`) is the
motion-graphics default the motion-graphics skill recommends.

---

**Design system.** All motion graphics use **TripleOneBars** (`design/tripleonebars/README.md`): Triple Red
`#E10600` as the only accent, onyx `#0A0A0A` / chalk `#F4F4F4` bases, Bebas Neue (uppercase display), Inter (UI),
JetBrains Mono (stats), Cairo 900 (Arabic), square corners, calm non-bouncy motion. It overrides every tool's
default style; its README says how to apply it per tool (ChatCut Design Style `d01c0f76f0`, HyperFrames prompt,
`tokens.css` for HTML tools, ffmpeg `drawtext`).

---

## 2. "I want to…" → use this

When two tools can do a job, take the first choice unless its row in §1 says it can't run where you are.

**Cut, captions, sound (the talking-head reel)**

| Goal | First choice | Fallback / partner |
|---|---|---|
| **Drop-in TripleOneBars reel (videos + SRT attached)** | **§3.G Default two-version pipeline** (start immediately → `<Name>_JeffNippard_TOB.mp4` + `<Name>_TripleOneBars.mp4` + `SOURCES.md`) | `tob-reels` (§3.F) when muscle tracking / `reel.json` workflow is needed |
| **English voiceover on app / screen-recording video** | **Kokoro-82M (`am_fenrir`)** via `vendor/lemo-opuscar/.venv` (§3.G / §4.14), lossless `-c:v copy`, ~6 dB duck | Deepgram / user-supplied VO |
| Word-timed transcript (any language) | **Deepgram nova-3** (`language=ar-EG` for Egyptian Arabic; configured in the cloud) | `scripts/transcribe.py` offline (§4.12); `npx hyperframes transcribe --model small --language <code>` (its default `small.en` *translates* non-English) |
| Strip silences, ums, false starts, repeated takes | **rough-cut** (cuts from the transcript) | ChatCut `clean_script`; never a global `silencedetect` or `auto-editor` threshold pass |
| **TripleOneBars coach reel** (technique breakdown, myth-busting, quiz, transformation, level breakdown, Ladies Only promo, class, interview, science fact, lead gen) in the Jeff Nippard Shorts style | **tob-reels** house skill (§3.F, §4.21): captions, muscle highlights, graphics, SFX, two masters | `t1motion` only when the user names it |
| Highlight a muscle on the body or on an anatomy figure | **tob-reels** `muscles_track.py` (on-body: male coaches, upright front/¾ shots) | anatomy figure (female coaches, Ladies Only, failed guard) |
| Burned-in captions, TripleOneBars, word highlight | **t1motion** when the skill is listed (account skill, not in this repo); else **HyperFrames** portrait captions styled with `tokens.css` (§3.A step 6) | pixel-style (its own word-by-word look); raea `<Captions/>` on a GPU machine. One caption system per reel |
| Add stock cutaways, keep the voice | **b-roll**: ChatCut `search_stock_media` → `curl` → `assemble.py` (§4.2) | `stock.py` if keys are set |
| The "pixel style" (word-by-word text, popping keyword, cards, face zoom → pull-out, SFX on every move) | **pixel-style** (§4.13), `"variant": "tripleonebars"` for TOB | Resolve guide in the skill |
| Music bed | **ACE-Step** `scripts/music.py` (cloud: Hub weights) | ChatCut `submit_music`; HyperFrames `media-use` catalog (sign-in) |
| Sound effects | **Openverse CC0/CC-BY**, licence verified per ID (`projects/ladies-only/motion/sfxlib/openverse/verify.sh`; `media-use`) | ChatCut `submit_sound`; MMAudio for foley (**non-commercial weights**) |
| Loudness to −14 LUFS / −1 dBTP | the §0 final encode | `npx hyperframes normalize-audio --lufs=-14` (its default is −16) |
| Fix eye contact | **gaze-correction-cam**, live while recording only | §4.11 |

**Cut a subject out (rotoscoping, §4.7)**

| Goal | First choice | Fallback |
|---|---|---|
| A **person** over new graphics / text behind the speaker / background swap | **RVM** `scripts/matte.py` (automatic, temporal) | `npx hyperframes remove-background` (per-frame, quick WebM + hole-cut plate) |
| **Any object** or **one person of several** (product, pet, hand, prop) | **SAM 2.1** `scripts/roto.py` with points/box the agent picks on a grid | Cutie; SAM 3 text prompt (cloud only, gated weights) |
| A **still** cutout (thumbnail, sticker, freeze-frame) | **rembg** `-m birefnet-general` / `birefnet-portrait -dc` | `rembg -m sam` with a point; `npx hyperframes remove-background x.jpg -o x.png` |

**Make graphics and whole reels in code**

| Goal | First choice | Fallback |
|---|---|---|
| Titles, lower thirds, overlays, kinetic text over footage | **HyperFrames** (§4.16), TOB tokens | Remotion (§4.17), raea (§4.6); `motion-graphics` router when unsure |
| Faceless explainer / story reel in a strong illustrated style | **animate** (§4.18: cut paper, riso, math, pixel…) or **lemo-opuscar** (§4.14: 99 styles) | HyperFrames `types/explainer.md` |
| 3D, games, GPU motion, cut takes by their words | **raea** (§4.6) | Tesseract-3d (§4.15) |
| Editable project the user can reopen (`.tsrct`), DAW-grade audio | **Tesseract** (§4.15), after the licence check | HyperFrames |
| Port an old Remotion / Lottie / Three.js piece | **remotion-to-hyperframes** | keep it in Remotion |
| Screen-recording demo, PR video | **OpenScreen** `openscreen-demo` (desktop app) | HyperFrames UI mock-ups, stageshow |
| Plan and approve graphics as stills first | **storyboard** | a plain `storyboard.md` / HTML board as in `projects/ladies-only/motion/storyboard/` |

**Research and reference**

| Goal | First choice | Fallback |
|---|---|---|
| "How was this reel made? Is it AI? How do I remake it?" | **rea-video** (§4.5) | HyperFrames `reverse-any-video` (Pro, paid) to rebuild |
| Download a reference video/audio/subtitles | **yt-dlp** (§4.19), media the user may use | — |
| Read posts, comments, transcripts, trends on X, Reddit, YouTube, Bilibili… | **Agent-Reach** (§4.20); no TikTok channel | built-in web tools |
| Split a video's audio into voice / music / effects | **rea-video** `stems` | ACE-Step track separation (GPU) |

---

## 3. Standard pipelines

Every pipeline ends in the §0 encode and QA. Masters are lossless (`-qp 0`) or ProRes; only the last step is lossy.

### A. Talking-head reel, raw take → posted

> TripleOneBars coach reels use §3.F (the `tob-reels` skill), not this pipeline.

0. **Ingest.** `ffprobe` the take. Phone footage is often variable frame rate: convert once to a CFR
   mezzanine (`ffmpeg -i raw.mov -vf fps=30 -c:v libx264 -crf 12 -c:a aac -b:a 256k take30.mp4`) and edit that,
   so mattes, captions and audio stay in sync. Never overwrite the original.
1. **Transcript** with word times (Deepgram nova-3; `ar-EG` for Egyptian Arabic), from the original take.
2. **rough-cut**: dead air and bad takes from the transcript → one keep-list → one ffmpeg pass (§4.1).
   Re-transcribe the cut (or shift the word times) before captions.
3. **Frame**: 1080×1920. Crop a 16:9 talking head with the face on the upper third line; check a still
   against the §0 keep-out boxes.
4. **Hook and plan.** First 1–2 s: the strongest line or picture, motion before the first word (Ladies Only:
   blur-zoom lands at 0.78 s, first word at 1.12 s). Plan each graphic with its time and its word; optional
   **storyboard** for approval.
5. **Rotoscope** only where a graphic must sit *behind* the speaker or the background changes (§4.7). Matte
   just those frames (Ladies Only matted frames 1–84 only) and exit graphics before a head crosses them
   rather than trusting the matte at contact.
6. **Captions and graphics** in TripleOneBars. Engines, in order: t1motion (if listed) → HyperFrames portrait
   (`npx hyperframes init reel --resolution portrait`, link `design/tripleonebars/tokens.css`; groups of 2–5
   words; one red highlight block gliding between words, as in `projects/ladies-only/motion/src/reel.html`;
   bottom edge y 1250–1450) → pixel-style for its look. Arabic in Cairo 900, English loanwords in Bebas Neue.
7. **B-roll** over lines that name something visual (§4.2); keep the voice.
8. **Music and SFX.** Bed ~25 % longer than needed (ACE-Step tails go silent), EQ'd out of the voice
   (−4 dB at 2.5 kHz, −2 dB at 350 Hz in Ladies Only), bed at about −23 LUFS before ducking ~5 dB under the
   voice. One SFX per visible event, aligned on its transient, CC0/CC-BY verified per ID, credited.
9. **Render** the master (HyperFrames `render --quality delivery`, or a frame-exact Playwright renderer like
   `projects/ladies-only/motion/render_hq.js` with **fps 30**, not its default 29.97), then §0.

### B. Reference reel → remake

1. `yt-dlp -f "bv*+ba/b" -o "ref/%(id)s.%(ext)s" <url>` (only media the user may analyse; `ref/` stays out of git).
2. `rea-video survey ref/x.mp4 -o out/ref` (look at the tiles), then `decompose`, `review`, `apply-review`,
   `summary`. Read `out/ref/VIDEO.md` first, then `video/timeline.md`; skip `breakdown.json`.
3. Route each shot: live → shooting plan; code → HyperFrames / animate / raea; captions → step A.6;
   music → ACE-Step; SFX → step A.8. Copy the structure and timing, never the creator's assets or identity.

### C. Faceless explainer / story reel, all in code

1. Pick the engine: **animate** for its procedural styles (intake default 9:16; set fps 30), **lemo-opuscar**
   for one of 99 named styles (`--size 1080x1920`, 30 fps), **HyperFrames** for TOB-branded explainers
   (`references/types/explainer.md`, `types/vertical.md`), **raea** for 3D on a GPU machine.
2. Style: a named animate/lemo style brings its own look; use it when the user asked for that style or for a
   client. Otherwise TripleOneBars.
3. Voice: the user's recording, or a TTS they approve; time pictures to the words.
4. Each engine's own review (`node tools/review.mjs`, `npx hyperframes check`, `raea check`), then §0.

### D. Product / object reel with cutouts

1. `scripts/roto.py clip.mp4 --grid f0.png`, look, pick points/box → `--check` → `--alpha-mov`/`--webm` (§4.7).
2. Stills for stickers and thumbnails: `rembg i -m birefnet-general -dc product.jpg product.png`.
3. Text behind the object: plate → text → cutout (layering recipes in §4.7), then §0.

### E. Software demo reel

OpenScreen `openscreen-demo` end to end with 9:16 export (`openscreen-deliver`). Needs the desktop app and its
MCP server on the user's machine; not possible in a cloud container. Otherwise mock the UI in HyperFrames.


### F. TripleOneBars coach reel (Jeff style — `tob-reels` skill)

The `tob-reels` house skill (`.claude/skills/tob-reels/SKILL.md`) provides the `reel.json` + muscle-tracking kit
(`validate.py` → `captions.py` → `prep.py` → `muscles_track.py` → `storyboard.py board` → `deliver.py` → `qa.py`).
Use it when on-body muscle tracking or the `reel.json` template pipeline is specifically needed; for standard drop-in
editing when the user attaches videos + SRT, use **§3.G** below (proven end-to-end on real TOB footage).

### G. Default drop-in TripleOneBars reel (Videos + SRT → 2 versions, start immediately)

**Trigger & zero-friction rule:** Whenever the user attaches or points to **video file(s)** (cut talking-head video +
optional B-roll) and an **SRT file** without asking for something else, **start editing immediately**—do not pause to
ask style, spec, or intake questions. Only ask if a file is missing/unreadable or if an unconfirmed promo claim
(price, offer, date, `@handle`) would otherwise be invented.

**Default deliverables** (written to the SRT/source folder unless another output folder is specified; never overwrite
source files):
- `<Name>_JeffNippard_TOB.mp4` — **Jeff Nippard × TripleOneBars style**
- `<Name>_TripleOneBars.mp4` — **Normal TripleOneBars style**
- `SOURCES.md` — Openverse commercial+modification-safe (`CC0`, `CC BY`, `CC BY-SA`) audio attribution & license log

**The 8 mandatory elements included by default in both versions:**
1. **Motion graphics** — bespoke TOB-branded cards, callouts, evidence charts/HUDs, CTA card; when featuring the
   TripleOneBars app, clone `https://github.com/7pka111223-jpg/T1Transfer.git` as needed and render faithful real app
   screens floating in 3D space (`perspective`, extruded bezel, sheen, `+Z` pop-out badges).
2. **Trendy visual, text, and sound hook (if needed)** — Frame 0–2.5 s must be a real, attention-grabbing hook frame
   (never black, never a bare logo) paired with an impact/riser/whoosh transient so the reel hooks both muted and unmuted.
3. **Word-synced bilingual captions** — Egyptian Arabic in **Cairo 900** + English terms in **Bebas Neue** (Latin script).
   Always cross-check the supplied SRT against offline dual-pass ASR (`egy-codeswitch-turbo-ct2` `language="ar"`, plus a
   targeted `language="en"` slice for rapid English movement names) to fix `0.3–0.9 s` SRT drift and trim trailing
   off-camera words (e.g. `"ماشي"`).
4. **Transitions** — color-matched B-roll cuts (match white balance/exposure on backlit B-roll), architectural red wipes,
   flash-blooms, subtle punch-ins.
5. **SFX** — verified Openverse CC0/CC-BY (`$TOB_MEDIA/sfx/` or fresh API hits), aligned on exact visual transients
   (hook land, every B-roll cut, card pop, wipe, CTA reveal).
6. **Background music** — commercial+modification-safe Openverse track (`CC0`, `CC BY`, or `CC BY-SA` only; flag
   `CC BY` / `CC BY-SA` attribution in `SOURCES.md`), EQ'd out of the vocal pocket (`-3..-4 dB @ 2.4–2.5 kHz`,
   `-2 dB @ 350 Hz`), sidechain-ducked under speech, with a dynamic lift/drop locked to the climax or CTA cut.
7. **Overlays (if needed)** — RVM depth-sandwich text behind speaker, freeze-frame lockout callouts with vector pointers,
   B-roll cutaways, floating 3D app screens, badges (`white-space: nowrap`).
8. **Instagram Reels safe zone** — `1080×1920`, `30 fps CFR` (upgrade `24 fps`/VFR sources via `fps=30`), all text,
   captions, badges, and graphics strictly inside `y = 210..1500` and `x = 60..940` (lower half), visually verified
   against the §0 keep-out red-box overlay.

**Side-by-side style split:**

| Aspect | Version 1: Jeff Nippard × TripleOneBars (`_JeffNippard_TOB.mp4`) | Version 2: Normal TripleOneBars (`_TripleOneBars.mp4`) |
|---|---|---|
| **Hook (0–2.5 s)** | Depth-sandwich kinetic title behind RVM matte (`scripts/matte.py --downsample 0.35`) when framing allows, plus clean hook text & sound | Peak B-roll climax or high-impact Onyx/Red hook panel on Frame 0 → flash-bloom into speaker + hit SFX |
| **Captions** | Calm plain outlined phrase captions (no box/pill, no karaoke) moving dynamically to empty space clear of face & graphics | Signature gliding `#E10600` Triple Red square (`0–4 px`) word-highlight bar anchored at `y = 1362 px` (`max-width: 760 px` centered) |
| **Motion & framing** | Subtle `1.10×–1.16×` digital punch-ins on key beats, freeze-frame callouts, evidence charts/HUDs, clean editorial cuts | Architectural red wipes, bold Onyx/Chalk cards, one **Hero Red-Field** moment per reel (caption highlight flips to Onyx during that moment so "one red thing per frame" holds) |
| **Music bed level** | Quieter under voice (~`-19 dB` relative to dialogue, smooth ducking) | Punchier beat-synced under voice (~`-16 dB` relative to dialogue, crisp CTA drop/lift) |
| **Brand guardrails** | `#E10600` one accent per frame, `#0A0A0A` Onyx, `#F4F4F4` Chalk, square `0–4 px` corners, non-bouncy cubic ease-out, **never small red body text on black**, **never on-body muscles on female coaches** | Same TripleOneBars tokens & guardrails |

**Proven M4 execution pipeline & gotchas (follow every run):**
1. **Probe & normalize CFR**: Use `/opt/homebrew/opt/ffmpeg-full/bin/ffprobe` and `ffmpeg`. Check fps/DAR/loudness;
   convert `24 fps` or VFR clips via `fps=30` and append `,setsar=1` after every `scale+crop` before `concat`.
2. **Visual & audio audit**: Extract 1–2 fps contact sheets of A-roll and B-roll to pick peak hook/cutaway moments and
   check lighting; run dual-pass ASR (`vendor/.venvs/asr/bin/python`) to align every SRT word to real speech.
3. **RVM matte (when using depth-sandwich)**: Run `vendor/.venvs/roto/bin/python scripts/matte.py ... --downsample 0.35`
   only on the hook/depth-sandwich frame range (~9–10 fps on M4 CPU).
4. **Deterministic Chromium PNG overlays**: Render 1080×1920 transparent PNG sequences via `/opt/homebrew/bin/node` +
   `vendor/lemo-opuscar/node_modules/playwright-core` driving `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
   with `--no-sandbox --disable-gpu --disable-dev-shm-usage --allow-file-access-from-files` using **4 parallel pages
   sequentially** (never two Chrome processes at once) and a 4-attempt screenshot retry loop.
   - **Mandatory font preloader**: include an `opacity: 0` `<div id="preload">` rendering all 4 local fonts
     (`BebasNeue`, `Inter`, `JetBrainsMono`, `Cairo` from `design/tripleonebars/fonts/`) so Chromium never measures
     fallback Arial metrics on Frame 0.
   - **Word highlight geometry**: measure word boxes via `getBoundingClientRect()` relative to `#capInner` before scaling;
     keep mixed Arabic+English cards to 2–4 words (`max-width: 760–780 px`); isolate trailing Arabic `؟` as its own
     Arabic token so BiDi never flips it onto the wrong side of an English word; set `white-space: nowrap` on all badges.
5. **Preview before full render**: Render a 6–8 keyframe preview contact sheet for each version and inspect it visually
   for typography, highlight alignment, BiDi ordering, and safe zones before running the full 30 fps render.
6. **Audio mix & master encode**: Mix dialogue + ducked Openverse music + transient-aligned SFX; master to §0 spec
   (`1080×1920`, `30 fps CFR`, H.264 High `yuv420p` BT.709, `+faststart`, AAC `48 kHz` stereo `256k`, `-14.0 ± 1.0 LUFS`,
   `≤ -1.0 dBTP`, mono-sum delta `≤ 2.5 dB`).
7. **Final delivery QA (mandatory)**: Inspect 1 fps final contact sheets + IG safe-zone overlay grids for both MP4s,
   verify `ffprobe`, `ebur128`, and mono-sum delta, and state clearly what was measured vs. what could not be heard.

**Special case — App screen-capture videos + English voiceover SRT:** When the user attaches screen-recorded app videos
and English VO SRT script(s), generate offline TTS via Kokoro-82M (`am_fenrir`, speed `1.02–1.12×`, `0.035 s` lead pad,
`0.004 s` fade-in, `≥ 0.25 s` tail) using `vendor/lemo-opuscar/.venv/bin/python`, sync each cue to 2 fps UI transitions,
preserve video losslessly (`-c:v copy`), duck any existing music/SFX bed (~`6 dB` via `-8 dB` base + `sidechaincompress`
`threshold=0.055:ratio=2.4:attack=25:release=320` + `-3 dB @ 2.4 kHz` vocal pocket), normalize to `-14 LUFS / ≤ -1 dBTP`,
and verify post-mix word timestamps with `faster-whisper`.

---

## 4. Tool cards

### 4.1 rough-cut — first-pass cut of talking-head footage
- **Repo:** matt-j-penny/rough-cut · **Skill:** `.claude/skills/rough-cut` · instructions only, no scripts.
- **Use when:** "rough cut", "remove silences / ums / bad takes", "jump cuts", raw narration to clean up.
- **Not for:** creative editing, music-driven cuts, multi-cam.
- **Method (non-negotiable):** derive *every* cut from a word-level transcript. Default gap threshold
  ≥0.4 s, keep ~120 ms padding each side. Use `silencedetect` only on a narrow window around one known
  timestamp, never as a global scan (music beds and room tone defeat fixed dB thresholds).
  For repeated takes keep the **last** clean one. Combine all cuts into one keep-list and cut once:
  ```bash
  ffmpeg -i input.mp4 -vn -acodec libmp3lame -q:a 2 source.mp3
  ffmpeg -i source.mp3 -ss <t-2> -t 4 -af silencedetect=noise=-30dB:d=0.15 -f null - 2>&1 | grep silence_
  ffmpeg -i input.mp4 -vf "select='between(t,0,4.1)+between(t,5.3,9.8)',setpts=N/FRAME_RATE/TB" \
         -af "aselect='between(t,0,4.1)+between(t,5.3,9.8)',asetpts=N/SR/TB" \
         -c:v libx264 -c:a aac -b:a 256k output.mp4
  ```
- **Transcript:** skill defaults to Deepgram (`DEEPGRAM_API_KEY`). Any source **with word timestamps** works
  (ChatCut transcripts via `find_transcript … includeWordTimestamps`, Whisper). Ask before switching provider.
  Egyptian Arabic: send Deepgram `model=nova-3&language=ar-EG`; offline, `scripts/transcribe.py` writes the same
  JSON shape (§4.12).
- **Gotchas:** tag HEVC output `-tag:v hvc1` for QuickTime. Don't switch editors mid-task: cut where the
  project already lives.

### 4.2 b-roll (free-b-roll) — free stock cutaways
- **Repo:** matt-j-penny/free-b-roll · **Skill name:** `b-roll` · scripts in `.claude/skills/b-roll/scripts/`.
- **Use when:** add stock footage / cutaways over an existing video while keeping its audio.
- **Find footage: default route, no keys** (no stock keys are configured; verified 2026-12-06):
  1. `mcp__chatcut__search_stock_media` with `kind:"video"`, a visual `query`, `orientation` matching the
     edit, `platforms:"pexels,pixabay"`. ChatCut searches with its own keys.
  2. Pick from title/tags/`durationSeconds`, then download a `downloadCandidates[].url` no larger than the
     edit (e.g. 1920×1080 for a 1080p edit, not the 4K default `downloadUrl`):
     `curl -sL -o broll/<id>.mp4 "<url>"`. Allowed hosts: `videos.pexels.com`, `images.pexels.com`,
     `cdn.pixabay.com`. Unsplash's image host is not allowed (photos only anyway).
  3. Append `author`, `license`, `pageUrl` to `broll/SOURCES.md` yourself (stock.py did this; ChatCut doesn't).
  4. Check each clip before placing it: `cropdetect` for baked-in black bars (a Pixabay test clip had
     them), and look at a frame.
- **Find footage with your own keys** (`PIXABAY_API_KEY`, `PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY` as env
  vars; sources without a key are skipped; skip this route when none is set):
  ```bash
  python3 .claude/skills/b-roll/scripts/stock.py search "drone shot of a city at night" --type video --n 6
  python3 .claude/skills/b-roll/scripts/stock.py get pexels:123456 --out-dir broll/   # appends credit to broll/SOURCES.md
  ```
  Search with a *visual description* per shot-list line, not the spoken words. Download only chosen clips.
- **Render** (verified here): cutaways full-frame, centre-cropped, original audio untouched, never overwrites.
  ```json
  {"video":"original.mp4","cutaways":[{"file":"broll/clip.mp4","at":4.0,"source_start":1.0,"duration":2.5}]}
  ```
  ```bash
  python3 .claude/skills/b-roll/scripts/assemble.py cutaways.json --out new-video.mp4
  ```
  Cutaways must be ordered, non-overlapping, inside both files; source dimensions must be even.
- **Test:** `python3 vendor/free-b-roll/tests/test_assemble.py` (a plain script, not pytest).

### 4.3 storyboard — review board for motion graphics
- **Repo:** matt-j-penny/storyboard · **Skill:** `.claude/skills/storyboard` · `scripts/storyboard.py`
  (`serve`, `check`, `next`, `apply`, `selftest`), `revise.py`, `proxy.py`.
- **Use when:** the user wants to see and approve each graphic as a still before it is built.
- **Needs:** `python3`, `ffmpeg`, `DEEPGRAM_API_KEY`, the `claude` CLI for "Apply comments", and a
  **Video Manifest** (`manifest.json`, from a `video-manifest` skill that is *not* installed here; ask for
  the creator's style or work without it).
- **Flow:** `timeline.json` (`fps`, `totalFrames`) + `words.json` (Deepgram nova-2) + `media/cam.mp4`
  (`ffmpeg -i v.mp4 -an -vf scale=960:540 -c:v libx264 -g 15 media/cam.mp4`) + `board.json` →
  `python3 $S/storyboard.py check <board>` until no `ERROR` → open the page.
- **Gotchas:** the launcher is an AppleScript `.app` (macOS only). Elsewhere run
  `python3 $S/storyboard.py serve <board> [port]` (default 8774) and open that port. `selftest` passes here. Never rename option IDs: reviews are keyed on them.

### 4.4 motion-graphics — router to the right graphics tool
- **Repo:** matt-j-penny/motion-graphics · **Skill:** `.claude/skills/motion-graphics` · catalogue in
  `references/catalogue.md` (HyperFrames default, Remotion, lemo-opuscar, Three.js, React Three Rapier,
  Postprocessing, pixelfx, librosa for beat timing, video-shotcraft, …).
- **Use when:** a graphic is described but no tool is named, or "which repo fits this?".
- **Flow:** restate (what, length, aspect, full-screen vs over footage → alpha) → score catalogue → name the
  pick and runner-up → install only that, with the user's OK → render one key-frame still first → full render
  → watch → report path.
- **raea is not in its catalogue:** consider it alongside Three.js when the user has a GPU machine.
- **Learn:** append user feedback to the entry's `Notes` line in the catalogue.

### 4.5 rea-video — reverse-engineer how a video was made
- **Repo:** JuneYaooo/rea-video (Apache-2.0) · **CLI:** `rea-video` (on PATH via the SessionStart hook;
  else `vendor/.venvs/rea-video/bin/rea-video`) · **Skill:** `.claude/skills/rea-video` (written in Chinese;
  reply in the user's language).
- **Use when:** "how was this made / is it AI / what footage / how to remake it", shot lists, stems.
- **Core commands** (all verified here except `--vlm`):
  ```bash
  rea-video memory                                  # stored prefs and corrections
  rea-video survey ref.mp4 -o out/ref               # agent-as-VLM: look at images, answer, rerun until done
  rea-video decompose ref.mp4 -o out/ref --lang en  # ~26 s for 8 s of video on CPU
  rea-video review out/ref && rea-video apply-review out/ref --by claude
  rea-video summary out/ref/breakdown.json
  rea-video stems ref.mp4 -o out/ref                # stems/vocals.wav, music.wav, effects.wav
  rea-video tiles ref.mp4 --start 12.3 --end 13.1 --every 0.1 -o out/ref/check.jpg
  ```
- **Outputs:** `VIDEO.md` (read first, ~2k tokens), `video/timeline.md`, `report.html`, `storyboard.jpg`,
  `audio.png`, `shots/`, `stems/`.
- **Rules:** never call "live vs AI" without looking at frames. The tool alone is weak on re-encoded platform
  downloads (88.6% accuracy vs 99%+ with visual review). Optional VLM: `GEMINI_API_KEY`, or
  `REA_VLM_BASE_URL` / `REA_VLM_API_KEY` / `REA_VLM_MODEL`.
- **Here:** separation models download from GitHub and work. Its face-detector URL (`github.com/.../raw/`) is
  refused by the cloud session's GitHub scoping, so `bootstrap.sh` pre-fetches the same pinned file from
  `media.githubusercontent.com` (verified: no more Haar fallback). Models cache in `~/.cache/rea-video/models`. OCR extras (`pip install -e "vendor/rea-video[ocr]"`)
  and ASR extras (`[asr]`) are not installed by default.

### 4.6 raea — Render Anything Engine (GPU; CPU fallback in the cloud)
- **Repo:** shinyobjectz/raea (FSL-1.1-ALv2) · **Skill:** `.claude/skills/raea` (from shinyobjectz/raea-skills),
  with sub-guides `motion.md`, `3d.md`, `sound.md`, `footage.md`, `graphics.md`, `plan.md`.
- **Use when:** code-rendered video and motion graphics in React/TS on the GPU, 3D (Bevy, glTF, splats,
  R3F), games, `raea cut` (cut footage by what is said), `raea check` (clipped text, contrast, safe areas,
  freezes, loudness).
- **Install (user's machine):** `curl -fsSL https://raea.io/install | sh` (Linux/macOS; read it first), or
  `irm https://raea.io/install.ps1 | iex` on Windows. Puts `raea` in `~/.local/bin` and its skill in
  `~/.claude/skills`. Needs a Vulkan / Metal / DX12 GPU. From source: `vendor/raea`, Rust + bun + CMake,
  `cargo build --release -p raea-cli --no-default-features`.
- **Hello:** `raea render hello.tsx -o hello.mp4`; one frame: `-o frame.png --frame 45`; QA: `raea check hello.mp4`.
- **Skill step 0 every time:** settle workspace and project (`raea workspace --json`, `raea project --json`)
  before making anything.
- **Cloud sessions:** the hook runs `scripts/bootstrap.sh --with-raea`, which installs the version in
  `tools/raea-version` (checksum-verified GitHub release) and Mesa's software Vulkan driver. Verified:
  `raea render` of a 1280×720, 60-frame composition at ~32 ms/frame. Expect heavy 3D, splats or long
  4K renders to be far slower than on a GPU. Render a single frame first.
- **Known raea bug (0.1.17-rc4):** after a successful render, `raea render` may exit 1 with
  `Could not find export 'spawn' in module 'raea:node/child_process'` (its post-render goal check).
  Judge success by the `APPLIED  N frames rendered` line and by looking at frames, not by the exit code.
- `raea doctor` checks the folder and skill against the installed version.

### 4.7 Rotoscoping — cut a subject out of its background (RVM, SAM 2.1, rembg)

Research with sources, licences and the tools not chosen: [`docs/research/rotoscoping-tools.md`](docs/research/rotoscoping-tools.md).
Install once: `scripts/install-ml.sh roto` (venv `vendor/.venvs/roto`: PyTorch CUDA or CPU, SAM 2.1 from the
pinned `vendor/sam2`, rembg, onnxruntime; SAM 2.1 tiny/small weights into `vendor/models/` from Meta's CDN).
On Windows the same venv is `vendor\.venvs\roto\Scripts\python.exe` (below: `$PY`).

| Subject | Tool | Prompt | Output |
|---|---|---|---|
| A person (talking head, dancer, athlete) | **RVM** `scripts/matte.py` | none, automatic | ProRes 4444 + audio, green comp, matte |
| Any object, or one person among several | **SAM 2.1** `scripts/roto.py` | points / box picked on a grid | ProRes 4444 + audio, VP9 WebM alpha, matte, PNG masks, contact sheet |
| A still (thumbnail, sticker, freeze-frame) | **rembg** | none (or a point with `-m sam`) | PNG with alpha |

**The loop, whatever the tool:** trim to the shot first → cut out → look at a contact sheet (hair, hands,
fast motion, the frame edges, the frames where the subject touches a graphic) → fix (more points, another
prompt frame, `--model resnet50`) → composite. Matte only the frames that need it.

#### 4.7a RobustVideoMatting: people, automatic
- **Repo:** PeterL1n/RobustVideoMatting (GPL-3.0; using it to make videos is fine) · **Helper:** `scripts/matte.py`.
- Recurrent (temporally stable) human matting; poor on objects and animals; it mattes **every** person in frame.
  ```bash
  $PY scripts/matte.py in.mp4 --alpha-mov speaker.mov   # ProRes 4444 + alpha, original audio
  $PY scripts/matte.py in.mp4 --green green.mp4          # composite on green, H.264
  $PY scripts/matte.py in.mp4 --matte matte.mp4          # greyscale alpha
  ```
  Any Python with numpy + onnxruntime works (`roto` venv; in the cloud also `vendor/.venvs/rea-video/bin/python`).
  `--model resnet50` for slightly better edges; `--downsample` 0.25 (1080p–4K close-up) … 0.6 (≤ 512 px or full
  body). CPU measured ~7.7 fps at 648×376 in the cloud container; on the laptop 90 frames at 1080×1920 took 25 s
  including the first-run weight download (verified to run on Windows 2026-12-20); trim long clips first.
- Shipped on `projects/ladies-only`: the speaker drawn over the title where it crossed her head, frames 1–84
  only; the DM card was timed to exit before her head reached it instead of trusting the matte at contact.

#### 4.7b SAM 2.1 via `scripts/roto.py`: any object, from points or a box
- **Repo:** facebookresearch/sam2 (code and weights Apache-2.0), pinned in `tools/repos.tsv`. Install from the
  repo only: the PyPI package named `sam2` is a third party's.
- **Agent loop** (coordinates are source pixels):
  ```bash
  $PY scripts/roto.py clip.mp4 --grid f0.png                         # 1. prompt frame + labelled 100 px grid: look at it
  $PY scripts/roto.py clip.mp4 --point 540,1100 --check chk.png      # 2. track, 6-frame sheet on a checkerboard: look
  $PY scripts/roto.py clip.mp4 --point 540,1100 --neg 300,400 \
      --alpha-mov cut.mov --webm cut.webm --matte matte.mp4          # 3. deliver (never overwrites)
  ```
  `--box X0,Y0,X1,Y1` instead of / with points; `--neg` to exclude; `--obj "p=X,Y;box=…"` adds more objects
  (merged into one alpha); `--frame N` puts the prompt on a later frame (tracks forward and back);
  `--start/--duration` trims; `--model tiny|small|base_plus|large` (default small); `--hard` for a binary
  mask; `--feather` px of edge blur (default 1). It warns which frames lost the subject: add a prompt there.
- **Speed and memory:** CUDA when available (`--device cpu` to force). Measured on the laptop (RTX 2000 Ada,
  model small, 1080×1920, 90 frames): tracking ~9.6 fps, whole run 67 s including model load, frame extraction
  and four encodes. Every trimmed frame is held at 1024×1024 in RAM (~12 MB) plus a uint8 alpha per frame:
  trim to the shot. On CPU expect a slow run: time 2–3 s first.
- **Verified** 2026-12-20 on a synthetic 1080×1920 clip (a disc crossing a busy test pattern): point on frame 0
  and on frame 45 (forward + backward tracking), ProRes 4444 + PCM audio, VP9 WebM alpha, matte, masks,
  contact sheet, and the §4.7e "text behind" composite. Not yet tested on real footage: check the first real
  run's contact sheet closely.
- Edges are a segmentation, not a hair-level matte. For a person, prefer RVM; for soft hair/fur in
  non-commercial work MatAnyone 2 can refine SAM's first mask (S-Lab licence, **non-commercial only**).
- **Text prompts** ("the red mug"): SAM 3 (gated Hugging Face weights → cloud session only). On the laptop the
  agent looks at the grid and picks the point itself, which works as well for a single subject.

#### 4.7c rembg: stills
```bash
RB=vendor/.venvs/roto/bin/rembg        # Windows: vendor\.venvs\roto\Scripts\rembg.exe
$RB i -m birefnet-general -dc product.jpg product.png       # objects, products, pets
$RB i -m birefnet-portrait -dc face.jpg face.png            # people
$RB i -m sam -x '{"sam_prompt":[{"type":"point","data":[724,740],"label":1}]}' in.jpg out.png
```
Always pass `-m`: the default `bria-rmbg` needs a paid BRIA licence for commercial use. Freeze-frame
sticker: `ffmpeg -ss T -i clip.mp4 -frames:v 1 f.png`, then rembg. Installed in the `roto` venv but not yet
run here: the first run of each model downloads its weights from GitHub (birefnet-general is large).

#### 4.7d Other cutout routes already in the skills
- `npx hyperframes remove-background in.mp4 -o subject.webm --background-output plate.webm` (`media-use`):
  people, per frame at 320×320, ~2 fps at 1080p on CPU; flickers on held objects. Fine for a quick HyperFrames
  layer; RVM is cleaner.
- HeyGen cloud cutout (`media-use generate --type cutout`): paid credits.
- Remotion `@remotion/video-matting`: needs a GPU and Hub weights. Tesseract `personMatte`: only inside a
  `.tsrct` render.

#### 4.7e Compositing recipes (ffmpeg)
```bash
# Text BEHIND the subject: plate → graphics (alpha MOV) → cutout on top
ffmpeg -i plate.mp4 -i graphics.mov -i cut.mov -filter_complex \
  "[0:v][1:v]overlay=format=auto[a];[a][2:v]overlay=format=auto,format=yuv420p[v]" \
  -map "[v]" -map 0:a? -c:v libx264 -crf 14 -c:a copy -n behind.mp4
# New background: background → cutout
ffmpeg -i bg.mp4 -i speaker.mov -filter_complex "[0:v][1:v]overlay=format=auto,format=yuv420p[v]" \
  -map "[v]" -map 1:a? -c:v libx264 -crf 14 -c:a aac -shortest -n swapped.mp4
# A cutout of seconds 4–6.5 only: trim with roto.py --start 4 --duration 2.5, then place it in time
ffmpeg -i plate.mp4 -i cut.mov -filter_complex "[1:v]setpts=PTS+4/TB[c];[0:v][c]overlay=eof_action=pass:format=auto[v]" \
  -map "[v]" -map 0:a? -c:v libx264 -crf 14 -c:a copy -n out.mp4
```
Graphics with alpha come from HyperFrames `render --format mov`, pixel-style `--overlay-only`, or a
Playwright renderer with a transparent page. Inside HyperFrames, put the cutout WebM on the top layer and mark
the text `data-layout-allow-occlusion` (`hyperframes/references/captions.md`). If the plate is zoomed or
blurred, apply the same transform to the cutout (Ladies Only copies the plate's scale and filter each frame).

Matte effects seen in top fitness Shorts (verified on the test clip 2026-12-20; `matte.mp4` from `--matte`).
Where they're used and why: [`docs/research/shorts-fitness-sports/jeff-nippard-editing-report.md`](docs/research/shorts-fitness-sports/jeff-nippard-editing-report.md).
```bash
# Full-body tint flash on the matted person, 1.0–1.3 s (luminance kept, so it reads as the person turning colour)
ffmpeg -i in.mp4 -i matte.mp4 -filter_complex \
 "[0:v]split[base][t];[t]format=gray,format=gbrp,curves=all='0/0.25 1/1'[g];\
  color=c=0xE10600:s=1080x1920:r=30,format=gbrp[c];[g][c]blend=all_mode=multiply:shortest=1[tint];\
  [1:v]format=gray[m];[tint][m]alphamerge[tm];[base][tm]overlay=enable='between(t,1.0,1.3)':format=auto,format=yuv420p[v]" \
 -map "[v]" -map 0:a? -c:v libx264 -crf 16 -c:a copy -n flash.mp4
# Glowing outline around the matted person (6× dilation = ring width; gblur = glow)
ffmpeg -i in.mp4 -i matte.mp4 -filter_complex \
 "[1:v]format=gray,split[m1][m2];[m1]dilation,dilation,dilation,dilation,dilation,dilation[d];\
  [d][m2]blend=all_mode=difference,gblur=sigma=3,curves=all='0/0 0.15/1 1/1'[ring];\
  color=c=0xE10600:s=1080x1920:r=30[c];[c][ring]alphamerge[glow];[0:v][glow]overlay=shortest=1:format=auto,format=yuv420p[v]" \
 -map "[v]" -map 0:a? -c:v libx264 -crf 16 -c:a copy -n outline.mp4
```
To tint only one of several people (a quiz guest, a contestant), matte that person alone with
`roto.py --point` rather than `matte.py`, which mattes everyone.

### 4.8 MMAudio — synced sound effects from video (or text)
- **Repo:** hkchengrex/MMAudio (code MIT; **weights CC-BY-NC 4.0, non-commercial**).
- **Use when:** silent b-roll, AI-generated clips, or screen motion that needs foley timed to on-screen events.
- **Not for:** speech (it produces gibberish voices) or music (low quality).
- **Install:** `scripts/install-ml.sh mmaudio` (venv `vendor/.venvs/mmaudio`, CUDA or CPU PyTorch picked
  automatically, ~35 s). On CPU, torchcodec must also come from the CPU index: the PyPI wheel is a CUDA
  build and fails with `libnvrtc.so.13: cannot open shared object file`. The script handles this.
- **Run** (from the repo dir, because demo.py downloads weights into `./weights` and `./ext_weights`):
  ```bash
  cd vendor/MMAudio
  ../.venvs/mmaudio/bin/python demo.py --variant small_16k --duration 8 --video clip.mp4 \
      --prompt "footsteps on gravel" --negative_prompt "music" --output /path/to/out
  ```
  Output `<name>.flac` + `<name>.mp4` (video with the new audio, cut to the shorter of clip and duration).
  Verified on CPU in the cloud container: `small_16k`, 8 s clip, ~2.5 min wall time. First run downloads
  ~6.3 GB (601 MB model into `weights/`, 2 GB synchformer/VAE into `ext_weights/`, 3.7 GB CLIP into
  `~/.cache/huggingface`). On CPU use `small_16k`. The default `large_44k_v2` (~3.9 GB, 44.1 kHz, better
  quality) is untested here; on a GPU it needs ~6 GB VRAM in fp16. Omit `--video` for text-to-audio. Keep
  clips near 8 s; for longer scenes generate per shot and mix.
- **Commercial work:** the license forbids it. Use ChatCut `submit_sound` or licensed SFX instead, and tell the user why.

### 4.9 ACE-Step 1.5 — music generation and editing
- **Repo:** ACE-Music/ACE-Step-1.5 (MIT; responsible-use disclaimer in README).
- **Use when:** original music beds (10 s–10 min), covers, repaint a section, vocal → accompaniment,
  stems, BPM/key/caption extraction, LoRA on a few songs for a channel's sound.
- **Install:** `scripts/install-ml.sh acestep` (needs `uv`; venv `vendor/.venvs/acestep`, Python 3.12;
  GPU → upstream's own `uv sync` with CUDA 12.8 wheels, CPU → the same pinned torch 2.10 as a CPU build, ~10 s).
- **Music bed, one command (GPU or CPU):**
  ```bash
  vendor/.venvs/acestep/bin/python scripts/music.py "calm lo-fi hip hop, soft piano, vinyl crackle" \
      --duration 30 --bpm 80 --out music/bed.wav        # add --seed N to repeat a result
  ```
  Turbo DiT only, no language model (`thinking=False`). Output: 48 kHz stereo WAV, about -18 to -20 LUFS.
  Verified on CPU in the cloud container (4 cores, 15 GB): 10 s clip in 46 s, 12 s in 47 s, plus 12–45 s
  model load. First run downloads ~10 GB into `vendor/ACE-Step-1.5/checkpoints` (from Hugging Face, falling
  back to ModelScope; ~35 min at the container's speed), including a 1.7B LM this path never loads.
  - **Memory:** on CPU the DiT loads in float32 and the process peaks at ~13.5 GB. Upstream's default VAE
    decode chunk was OOM-killed in a 15 GB container (exit 137); `music.py` sets
    `ACESTEP_VAE_DECODE_CHUNK_SIZE=32` on CPU, which fixed it. Below ~16 GB RAM, expect failure.
    Run nothing else heavy alongside it: a Playwright/Chromium render at the same time got it OOM-killed in
    the decode step, after ~9 min of generation, with nothing written.
  - **Silent tail:** both CPU test clips ended in silence (1.8 s of 10 s, 2.5 s of 12 s). Ask for ~25% more
    than the edit needs and trim, or loop/crossfade. Check with
    `ffmpeg -i bed.wav -af silencedetect=n=-50dB:d=0.5 -f null -`.
- **Full app (GPU recommended), from `vendor/ACE-Step-1.5`:**
  ```bash
  uv run acestep          # Gradio UI on :7860 (models auto-download)
  uv run acestep-api      # REST on :8001: POST /release_task → POST /query_result → GET /v1/audio?path=
  ```
  Python API: `AceStepHandler().initialize_service(config_path="acestep-v15-turbo")`,
  `GenerationParams(caption=..., bpm=..., duration=...)`, `generate_music(...)` (see `docs/en/INFERENCE.md`).
  Non-interactive CLI: `python cli.py --config config.toml` (make the toml once with `--configure`).
- **Model choice:** ≤6 GB VRAM → `acestep-v15-turbo`, no LM; 8–16 GB → turbo + `acestep-5Hz-lm-0.6B/1.7B`;
  ≥20 GB → XL. macOS: `start_gradio_ui_macos.sh` (MLX).
- **Editing use:** set `duration` to the edit length and `bpm` to the cut rhythm; align cuts to beats
  (librosa onset detection). Rule of thumb: sit music well under the voice (often quoted as 18–24 dB below dialogue), or duck it.

### 4.10 OpenScreen — screen-recording demos (desktop app)
- **Repo:** getopenscreen/openscreen (MIT) · **Skills:** `openscreen-demo` (entry point), `-capture`,
  `-motion`, `-effects`, `-sound`, `-review`, `-deliver`.
- **Use when:** demo video of an app/feature, PR video, launch clip for X/LinkedIn/README: zooms that follow
  the cursor, callouts, webcam bubble, captions, GIF/MP4 export.
- **Install (user's machine):** macOS `brew install --cask openscreen`; Windows Microsoft Store; Linux
  `.deb` / `.rpm` / AppImage from Releases. Then `claude mcp add openscreen -- "<app executable>" mcp`.
- **Headless CLI:** `openscreen record --duration 20 --project demo.openscreen --json`,
  `openscreen export demo.openscreen -o demo.mp4 --json`.
- **Rules:** nothing is posted without the user's explicit yes. Not runnable in a cloud container.

### 4.11 gaze-correction-cam — eye contact while recording
- **Repo:** WangWilly/gaze-correction-cam · prebuilt macOS 14+ app (Google Drive link in its README) that
  exposes a "Gaze Correction Camera" virtual camera; Python source runs a preview window only.
- **Use when:** *before* recording: the speaker reads notes and should look into the lens. Select the virtual
  camera in OBS / QuickTime / Zoom and record through it.
- **Cannot:** fix already-recorded footage. The Python CLI takes a webcam ID (`--camera` is an int) and shows a
  `cv2.imshow` window; there is no file input or output. Making it process files needs new code (feed
  `cv2.VideoCapture(path)` frames through `GazeCorrector` and write with ffmpeg). Offer that as a project, not
  a quick step.
- **Source install:** Python 3.12+, Poetry, CMake, pkg-config; TensorFlow ≥2.19 + dlib + mediapipe; weights
  from the repo's Releases into `lm_feat/` and `weights/warping_model/flx/12/{L,R}/`.

### 4.12 Egyptian Arabic speech-to-text (Deepgram `ar-EG`, or local Whisper)
- **Install (local):** `scripts/install-ml.sh asr` (~1 min; ~4 GB: large-v3 2.9 GB in the Hugging Face cache, `egy` 0.8 GB, venv 0.4 GB): venv `vendor/.venvs/asr` (faster-whisper,
  `av<19`), Whisper large-v3, and an int8 CTranslate2 copy of
  `mohammedaly22/whisper-large-v3-turbo-egyptian-code-switching` in `vendor/models/asr/` (both MIT).
- **Run:**
  ```bash
  vendor/.venvs/asr/bin/python scripts/transcribe.py talk.mp4 --out talk.words.json --srt talk.srt  # egy (default)
  vendor/.venvs/asr/bin/python scripts/transcribe.py talk.mp4 --out talk.words.json --model large
  ```
  Output is a Deepgram-shaped `/v1/listen` JSON (`results.channels[0].alternatives[0].words[]`), so rough-cut and
  storyboard read it unchanged. `--srt` writes ≤7-word / ≤3.5 s cues split at punctuation. VAD is on by default
  (`--no-vad` to disable); `--language auto` for mixed or unknown languages. Never overwrites outputs.
- **Cloud (best):** Deepgram nova-3 with `language=ar-EG` (nova-2 rejects Arabic with HTTP 400):
  ```bash
  curl -s "https://api.deepgram.com/v1/listen?model=nova-3&language=ar-EG&smart_format=true&punctuate=true" \
       -H "Authorization: Token proxy-injected" -H "Content-Type: audio/mpeg" --data-binary @source.mp3 > talk.words.json
  ```
- **Measured** (2026-12-06; 20 clips, 503 s of Egyptian TV speech from the MGB-3 test set; WER after Arabic
  normalisation; 4-core CPU, int8):

  | Engine | WER | CER | Speed | Notes |
  |---|---|---|---|---|
  | Deepgram nova-3 `ar-EG` | **32.7%** | **20.4%** | 13 s total (cloud) | best; needs network |
  | Whisper large-v3 (`--model large`) | 39.3% | 23.5% | 1.66× real time | tidies speech: drops stutters/fillers and sometimes the last seconds (not VAD: also with `--no-vad`) |
  | large-v3-turbo (base) | 42.6% | 25.7% | 0.42× | not installed: no gain over `egy` |
  | Egyptian code-switch turbo (`egy`, default) | 43.1% | 24.0% | 0.55× | verbatim, English in Latin script, digits; its WER is inflated by the reference spelling English and numbers in Arabic |
  | Marwan101 Egyptian turbo | 38.6% | 22.2% | 0.44× | **not installed: no licence on the model card** |

  Treat the gaps between local models as rough: 20 clips is a small sample, and the reference is broadcast TV,
  not a phone-mic reel.
- **Which to use:** rough-cut and storyboard → Deepgram `ar-EG`; if offline → `egy` (keeps the fillers and
  stutters that rough-cut must see). Arabic captions → `egy` SRT (Latin English words, digits match the brand
  rule), styled in Cairo 900. `large` only when a clean, tidied transcript matters more than verbatim timing.
- **Gotchas:** PyAV 19 breaks faster-whisper (`metadata_errors` TypeError): keep `av<19`. Read every caption
  before burning it in: all models still mishear names and technical terms. A bare "ال" before an English word
  is merged into one token (`الـexperiments`).

### 4.13 pixel-style — the "pixel style" talking-head look (house skill)

- **What:** Vlad Sateev's "pixel style" (YouTube `CmM7GLr6j60`) turned into a skill: grade, word-by-word text
  with one popping keyword, video pop-up cards, red pixel trails, guide line, zoom on the face then a
  fast-then-slow pull-out onto a background plate, and a sound on every move. Built from the tutorial's
  narration (the video itself was blocked by the proxy), so its timings are his and its sizes/colours are
  chosen defaults; see `references/source-breakdown.md`.
- **Use when:** someone asks for this look or its parts, with FFmpeg or DaVinci Resolve.
- **Commands:**
  ```bash
  S=.claude/skills/pixel-style/scripts/pixel_style.py
  python3 $S spec.json --words talk.words.json --preview 1.3    # one still
  python3 $S spec.json --words talk.words.json                  # full render + SFX mix
  python3 $S spec.json --words talk.words.json --overlay-only   # ProRes 4444 alpha for Resolve
  ```
  Times in the spec can be `"word:video"` (needs the word-timed transcript). Spec reference and plain-ffmpeg
  recipes: `references/ffmpeg.md`; Resolve: `references/resolve.md`.
- **Brand:** `"variant": "tripleonebars"` for TOB videos: no overshoot, no glow, no pixel trails, square cards,
  Triple Red, Bebas Neue (`references/tripleonebars.md`). `"faithful"` only for client/other-brand work.
- **Gotchas:** synth SFX (`synth:*`) are placeholders, use ChatCut `submit_sound` or library sounds for
  delivery; `--overlay-only` has no footage, grade or camera move; it refuses to overwrite the source.
  This is a **house skill**: not vendored, survives `sync-skills.sh`, and is edited by hand.

### 4.14 lemo-opuscar — 99 code-made film styles
- **Repo:** lemomo-ai/lemo-opuscar · **Skill:** `.claude/skills/lemo-opuscar` (a loader) · library in `vendor/lemo-opuscar/`.
- **Use when:** a faceless reel in a *named* style (ukiyo-e, watercolor, blueprint, Swiss motion, LiDAR, …)
  or the user wants to keep a custom style. The skill runs its own brief → treatment → look → produce loop
  (`AGENTS.md` in the library); a film takes 30–60 min of agent time.
- **Reels:** default is 1920×1080 at 24 fps: pass `--size 1080x1920` to every render tool and render at 30 fps
  (§0). Subtitles burned in + `.srt`; `core/render/mux.sh` normalises to −14 LUFS.
- **Setup:** `LEMO_OPUSCAR_HOME=vendor/lemo-opuscar sh .claude/skills/lemo-opuscar/scripts/setup.sh`, then
  `… setup.sh deps` (Node 20+, ffmpeg 7+, Python 3.11+; on Windows via Git Bash). On this Mac, the optional
  `voice` tier is installed in `vendor/lemo-opuscar/.venv` with offline **Kokoro-82M** (`kokoro-v1.0.onnx` +
  `voices-v1.0.bin`; `am_fenrir` verified for English app/promo voiceovers in §3.G), and `vendor/lemo-opuscar/node_modules/playwright-core`
  drives local Google Chrome for deterministic PNG renders. ✦ styles need an image generator the user provides.
- **Licence:** code MIT, docs CC BY-NC 4.0, demos CC BY 4.0; films you make are yours, commercial included; six
  demo TTS voices and Clawd are excluded (`UPSTREAM-LICENSE`). Each style brings its own look: TripleOneBars
  does not apply unless the user asks for a TOB version.

### 4.15 Tesseract — editable `.tsrct` video, motion, 3D, audio and design
- **Repo:** mirage-hq/Tesseract · **Skills:** `tesseract-video` (footage edits), `-motion` (2D overlays),
  `-audio` (DAW, ducking, loudness report), `-design` (PNG stills, thumbnails), `-3d`, `-editor` (browser editor).
- **CLI:** `tsrct` 0.10.0 (`references/cli-version.txt`), not installed by bootstrap. Windows: download
  `tesseract-0.10.0-windows-x86_64.zip` + `.sha256` from the GitHub release, check the hash, `Expand-Archive`,
  `powershell -ExecutionPolicy Bypass -File <dir>\install.ps1` → `%LOCALAPPDATA%\Tesseract\bin\tsrct.cmd`
  (unsigned: SmartScreen may warn; follow the org's approval, never bypass). Linux: Vulkan + external ffmpeg for H.264.
- **Reels:** `tsrct project create` is 1080×1920 by default; export H.264/AAC 1080p30 (~10 Mbps), loudness
  −16 to −14 LUFS measured on the encoded file (don't re-normalise it). Its caption default (rounded box at
  y 1550–1770) sits **inside** the bottom UI zone: move it to §0's caption band and square the corners.
- **Licence (decide first):** proprietary Mirage terms; a business with ≥ US$1M annual revenue needs a separate
  written agreement for commercial use; telemetry is opt-out. Ask before using it for client work.

### 4.16 HyperFrames — HTML/CSS/GSAP video, captions, cutouts, catalog
- **Repo:** heygen-com/hyperframes (Apache-2.0) · **Skills:** `hyperframes` (start here), `hyperframes-cli`,
  `hyperframes-registry` (~450 blocks), `media-use` (music, SFX, voice, cutouts, grades), `reverse-any-video`
  (Pro), `style-sampling` (Pro, long-form), `figma`, `remotion-to-hyperframes`, `slideshow` (live decks only:
  never for reels). Community skills are not synced.
- **Reels:** `npx hyperframes init <dir> --resolution portrait` (the default is 16:9); read
  `references/types/vertical.md` and `references/captions.md`. Then `check` (with `--safe-zone tiktok|reels`),
  `snapshot`, `render --quality delivery --fps 30 -o out.mp4`, `ffprobe` the result. Needs Node ≥ 22.19,
  ffmpeg, Chrome (`npx hyperframes browser ensure`). The skills ask to send a usage beacon once; say no if the
  user prefers.
- **Captions:** `npx hyperframes transcribe take.mp4 --model small --language <code> --json` (the default
  `small.en` translates other languages; for Arabic use Deepgram and convert). Groups of 2–5 words, each with a
  hard exit.
- **TripleOneBars:** link `design/tripleonebars/tokens.css`. Registry caption presets that bounce, glow, use
  pills, particles or gradients (`caption-neon-glow`, `-pill-karaoke`, `-emoji-pop`, media-use's "Social"
  and "Hype") are off-brand; `caption-highlight` restyled with TOB tokens is the closest fit.
- Paid parts: cloud render, `reverse-any-video`, `style-sampling`, HeyGen catalogs/cutouts (sign-in/credits).

### 4.17 Remotion — programmatic React video
- **Repo:** remotion-dev/remotion · **Skills:** `remotion-best-practices` (router), `-create`, `-render`,
  `-captions`, `-markup`, `-studio`, `-maps`, `-elements`, … (contributor skills in `.agents/` are not synced).
- **Reels:** `npx create-video@latest --yes --blank --no-tailwind reel`, set `width={1080} height={1920}
  fps={30}` on `<Composition>`, `npx remotion render <id> out/reel.mp4`; alpha overlays with
  `--codec=prores --prores-profile=4444 --pixel-format=yuva444p10le`. Its layout guide's 80/100 px margins are
  smaller than §0's: use §0.
- whisper-webgpu captions and `@remotion/video-matting` need a GPU; `remotion.media` meme SFX carry no stated
  licence: don't use them for client work.
- **Licence:** free for individuals and companies of up to 3 people; larger teams need a company licence
  (`remotion-license`). Prefer HyperFrames when that is unresolved.

### 4.18 animate — procedural canvas reels
- **Repo:** cth9191/animate (MIT) · **Skill:** `.claude/skills/animate` (tools are relative to it).
- **Use when:** a 20–60 s explainer, history or story in cut paper, crosshatch, riso, sketchbook, math (manim
  look), pixel, isometric, or a look matched from references. It runs three check-ins (story, look, storyboard)
  before animating.
- **Reels:** intake default 9:16 1080×1920 at 24 fps: set 30. `node tools/export.mjs pieces/<name> --share
  --formats 9:16,1:1,16:9` lays each shape out (not a crop); `node tools/review.mjs pieces/<name>` fails text
  under the phone UI and measures loudness (−14 LUFS).
- **Needs:** Node 18+, `npm i -g playwright && npx playwright install chromium`, ffmpeg; `faster-whisper` for
  voice-over word times. Fonts must be installed system fonts (no web fonts in its single file), so a TOB
  version needs Bebas Neue / Inter / Cairo installed on the machine.

### 4.19 yt-dlp — download references
- **Repo:** yt-dlp/yt-dlp (Unlicense) · **Venv:** `vendor/.venvs/yt-dlp` (bootstrap; on PATH via the hook).
  ```bash
  yt-dlp -f "bv*+ba/b" -o "ref/%(id)s.%(ext)s" "<url>"                    # best video+audio
  yt-dlp --write-auto-subs --sub-langs "en.*,ar.*" --skip-download "<url>" # captions only
  yt-dlp -x --audio-format wav -o "ref/%(id)s.%(ext)s" "<url>"            # audio only
  ```
  Windows path: `vendor\.venvs\yt-dlp\Scripts\yt-dlp.exe`. Only media the user may use; keep it out of git
  (`*.mp4` etc. are ignored). Feed downloads to rea-video (§3.B).

### 4.20 Agent-Reach — read-only research across platforms
- **Repo:** Panniantong/Agent-Reach (MIT) · **Skill:** `agent-reach` · **Venv:** `vendor/.venvs/agent-reach`.
- `agent-reach channels`, `agent-reach read "<url>"`, `agent-reach youtube search "<topic>"`. JSON out.
- **Use when:** researching hooks, comments, transcripts and trends (YouTube subtitles, Reddit, X, Bilibili,
  XiaoHongShu…). **No TikTok channel**; Instagram returns profile and post descriptions only. Never posts,
  never logs in for the user; login channels copy a site's session from Chrome only after the user agrees.

### 4.21 tob-reels - TripleOneBars coach reels, Jeff Nippard Shorts style (house skill)
- **Skill:** `.claude/skills/tob-reels` (written here, no upstream). **Venv:** `vendor/.venvs/track` (`scripts/install-ml.sh tobreels`).
- **Run:** `S=.claude/skills/tob-reels/scripts`; `validate.py` → `captions.py` → `prep.py` → `muscles_track.py` → `storyboard.py board` → `deliver.py` → `qa.py`. Specs in `projects/<name>/reel.json`; media under `TOB_MEDIA` (default `~/video-research/tob-reels/<name>/`; `C:\Users\<you>\video-research\tob-reels\<name>\` on Windows), never in the repo.
- **Use when:** any request to cut, caption or render a TOB coach video. **Not for:** other brands, screen demos (§3.E).
- **Gotchas:** on-body muscles never on Farah, Rowaida, Donia or Ladies Only (figure only); text is rendered in Chromium (Pillow can't shape Arabic); levels always English; Tesseract's matte is blocked on the corporate network. Unproven on real TOB footage.

---

## 5. House rules for any edit

1. Never overwrite source media; render to a new path (b-roll, matte.py and roto.py refuse to overwrite).
2. Look before claiming: extract frames (`ffmpeg -ss T -i f -frames:v 1 x.png`) or contact sheets at every
   cut, cutaway, graphic and matte, and check audio sync, before saying it's done.
3. Cut from transcripts, not loudness. Word timestamps or it isn't a cut list.
4. Record source and license of every outside asset (`broll/SOURCES.md`, `sfx/CREDITS.md`). Licences that
   need a decision before client or monetised work: MMAudio weights and MatAnyone (non-commercial),
   Tesseract (businesses ≥ US$1M revenue need an agreement), Remotion (teams > 3 need a company licence),
   rembg's default `bria-rmbg` (paid), lemo-opuscar docs (CC BY-NC; films are yours). RVM is GPL-3.0 if you
   redistribute it in software (outputs are yours).
5. Say plainly when a tool can't run in the current environment, and name the fallback. Never simulate a render.
6. Every reel meets §0 (1080×1920, 30 fps, −14 LUFS, safe zones) whatever the engine's default.

## 6. ContentAgent skills (rough-cut, b-roll, storyboard, motion-graphics)

These four come from the "ContentAgent" suite and open with `references/before-you-start.md`, which asks to
run `~/.contentagent/scripts/update.sh` and to connect "Content OS". Neither exists here. Per `CLAUDE.md`,
skip the update check and Content OS and work in **standalone mode** (`references/standalone.md`): local files
in `contentagent/`, user-supplied style. Upstream ships those reference files as symlinks into the author's
private monorepo, so `scripts/sync-skills.sh` copies the real ones from motion-graphics.

## 7. Maintaining the toolkit

| Task | Command |
|---|---|
| Install / repair (also runs automatically at session start; cloud adds `--with-raea`) | `scripts/bootstrap.sh [--with-raea]` |
| Install MMAudio / ACE-Step / Egyptian ASR / rotoscoping (on demand, picks CUDA or CPU PyTorch) | `scripts/install-ml.sh mmaudio\|acestep\|asr\|roto\|tobreels\|all` (Windows: run it with Git Bash, `%LOCALAPPDATA%\Programs\Git\bin\bash.exe`; macOS: see "macOS (Apple Silicon) setup" in §1) |
| Make the skills available in every project on this machine | `scripts/bootstrap.sh --global` |
| Re-copy skills from `vendor/` into `.claude/skills/` | `scripts/sync-skills.sh` |
| Move pins to upstream HEAD (all or named; `raea-cli` = raea binary) | `scripts/update-tools.sh [name ...]`, review `git diff`, commit |
| Add a repo | add a line to `tools/repos.tsv` (`name url commit role`), run bootstrap, add a `copy` line in `sync-skills.sh` if it ships a skill, add a card here |

The SessionStart hook (`.claude/hooks/session-start.sh`) runs bootstrap synchronously: well under a minute on a
fresh container (the Editing environment's setup script has usually done the clones already), about 0.1 s when
everything is in place. It puts `rea-video`, `yt-dlp`, `agent-reach` and `raea` (`~/.local/bin`) on PATH for
the session. Skills from HyperFrames, Remotion and Tesseract are copied selectively (see `sync-skills.sh`):
their contributor-only and community skills stay in `vendor/`.
