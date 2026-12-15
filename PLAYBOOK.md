# Video Editing Playbook

The agent's field guide to the toolkit installed in this repository: what each tool is, when to reach for
it, when not to, and the exact commands. Read section 1 before promising anything. Most failures come from
running a GPU or desktop tool somewhere it cannot run.

- Pinned versions: [`tools/repos.tsv`](tools/repos.tsv)
- Full upstream checkouts: `vendor/<name>/` (git-ignored, recreated by `scripts/bootstrap.sh`)
- Agent skills: `.claude/skills/<name>/` (committed, so they load in every session of this repo)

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
| **RobustVideoMatting** | model | ✅ **CPU via `scripts/matte.py`** (ONNX, verified) | ✅ PyTorch/CUDA, real-time | ✅ CoreML / CPU |
| **MMAudio** | model (video → sound) | ✅ **CPU, slow**: `small_16k` verified, ~2.5 min per ≤8 s clip (mostly model load) | ✅ ~6 GB VRAM | ⚠️ untested upstream |
| **ACE-Step 1.5** | model (text → music) | ✅ **CPU via `scripts/music.py`** (verified: ~47 s per 10–12 s clip + ~15–45 s load; peaks ~13.5 GB RAM) | ✅ ≥4 GB VRAM | ✅ MLX scripts |
| **Egyptian Arabic ASR** (`scripts/transcribe.py`) | local Whisper models, word timestamps | ✅ **CPU**: `egy` ~0.55× real time, `large` ~1.7× (verified) · Deepgram `ar-EG` in the cloud is more accurate | ✅ float16, much faster | ✅ CPU |
| **OpenScreen** | desktop app + MCP + 7 skills | ❌ needs a display and the installed app | ✅ (Linux: X11/PipeWire) | ✅ |
| **gaze-correction-cam** | live webcam tool | ❌ webcam only, no file input | ⚠️ Python source only | ✅ prebuilt app |
| **pixel-style** (house skill) | skill + `pixel_style.py` (ffmpeg + numpy + Pillow) + Resolve guide | ✅ **CPU, verified**: ~0.5 s/frame at 1080×1920 with motion blur ×3; previews in seconds | ✅ | ✅ (Resolve steps untested) |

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

| Goal | First choice | Fallback / partner |
|---|---|---|
| Strip silences, ums, false starts, repeated takes from talking-head footage | **rough-cut** | ChatCut `clean_script` + Script edits if the project lives in ChatCut |
| Add stock cutaways over a talking head, keep original audio | **b-roll**: ChatCut `search_stock_media` → `curl` → `assemble.py` (§4.2) | `stock.py` if keys are set; ChatCut `edit_item` if the project lives in ChatCut |
| Plan and approve motion graphics before building them | **storyboard** | a plain shot list (`storyboard.md`) if no Deepgram key |
| Pick a tool for a title, lower third, 3D shot, explainer | **motion-graphics** (router), styled with TripleOneBars; **t1motion** skill first for TripleOneBars talking-head reels | builds with HyperFrames / Remotion / Three.js / raea |
| "How was this video made? Is it AI? How do I remake it?" | **rea-video** | — |
| Split a video's audio into voice / music / effects stems | **rea-video** `stems` | ACE-Step track separation (GPU) |
| Remove / replace the background behind a person (no green screen) | **RobustVideoMatting** via `scripts/matte.py` | ChatCut segmentation effects |
| Generate synced sound effects / foley for a silent or AI clip | **MMAudio** (GPU; CPU works, ~2.5 min per clip) | ChatCut `submit_sound`; raea `raea make sao` |
| Generate a music bed, cover, or stems; get BPM/key of a track | **ACE-Step 1.5** (`scripts/music.py` for beds; GPU for covers, stems, long tracks) | ChatCut `submit_music`, library music |
| Word-timed transcript or captions of Egyptian Arabic (or Arabic + English) speech | **Deepgram nova-3 `language=ar-EG`** (most accurate, already configured) | `scripts/transcribe.py` (local, §4.12): `egy` for captions, `large` offline |
| Code-rendered video, motion graphics, 3D scenes, games on GPU | **raea** | HyperFrames, Remotion |
| Screen-recording demo of an app, auto zooms, cursor polish, PR video | **OpenScreen** (`openscreen-demo`) | raea / HyperFrames UI mock-ups |
| Fix eye contact (speaker reading a script) | **gaze-correction-cam**, only live during recording | see §4.11 for what it cannot do |
| Edit a talking head in the "pixel style" (word-by-word text with one popping keyword, video cards, red pixel trails, face zoom → pull-out, SFX on every move) | **pixel-style** (`pixel_style.py`, §4.13); `"variant": "tripleonebars"` for TOB videos | DaVinci Resolve steps in `references/resolve.md`; overlay MOV + Resolve (hybrid); t1motion for plain TOB graphics |

---

## 3. Standard pipelines

### A. Talking-head video, raw take → publishable

1. **rough-cut**: transcribe the *original* file with word timestamps → find dead air and bad takes from
   the transcript → refine each cut in a ±2 s `silencedetect` window → one keep-list → one ffmpeg pass.
2. **RobustVideoMatting** (optional): `scripts/matte.py rough.mp4 --alpha-mov speaker.mov` when the speaker
   goes over a new background or graphics go *behind* them.
3. **storyboard** (optional): one still per planned graphic, Accept / Revise / New idea, before building.
4. **motion-graphics** → build the accepted graphics (alpha MOV when over footage).
5. **b-roll**: shot list from what is *said*, `stock.py search` → `get` → `assemble.py`.
6. **ACE-Step** or library music under the voice; **MMAudio** for foley on silent b-roll (slow on CPU).
7. Check frames before, during and after every cut and cutaway; check audio sync. Never overwrite the source.

For the **pixel style**, run steps 1 and 5 as usual, then replace step 4 with **pixel-style** on the
rough cut (it grades, moves the camera, adds text/cards and the SFX layer); add music after.

### B. Reference video → remake

1. `rea-video survey ref.mp4 -o out/ref` (agent looks at the tiles), then `decompose`, `review`,
   `apply-review`, `summary`.
2. Read `out/ref/VIDEO.md` first, then `video/timeline.md`. Do not read `breakdown.json` (hundreds of KB).
3. Follow the per-shot route: live shots → shooting plan; code shots → motion-graphics / raea / Remotion;
   AI shots → capsule-cinema or ChatCut; music → ACE-Step; SFX → MMAudio.

### C. Software demo / PR video

OpenScreen `openscreen-demo` end to end (record → zoom/callouts → sound → review → export → attach to PR).
Needs the desktop app and its MCP server on the user's machine; not possible in a cloud container.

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

### 4.7 RobustVideoMatting — background removal for people
- **Repo:** PeterL1n/RobustVideoMatting (GPL-3.0) · **Helper:** `scripts/matte.py` (this repo).
- **Use when:** cut a person out of normal footage (no green screen): new background, text behind the
  speaker, alpha overlay. Human-specific; poor on objects or animals.
- **CPU (works here, verified):**
  ```bash
  PY=vendor/.venvs/rea-video/bin/python
  $PY scripts/matte.py in.mp4 --alpha-mov speaker.mov   # ProRes 4444 + alpha, original audio
  $PY scripts/matte.py in.mp4 --green green.mp4          # composite on green, H.264
  $PY scripts/matte.py in.mp4 --matte matte.mp4          # greyscale alpha
  ```
  `--model resnet50` for slightly better edges; `--downsample` 0.25 (4K/1080p close-up) … 0.6 (≤512 px or
  full body). Measured ~7.7 fps at 648×376 on this container. Long 1080p clips are slow on CPU: trim first.
- **GPU (user's machine):** `pip install torch torchvision av tqdm pims` (the pinned torch 1.9 in
  `requirements_inference.txt` won't install on modern Python), then `convert_video(...)` from
  `vendor/RobustVideoMatting/inference.py`; README shows HD at ~104 fps on a 1080 Ti.
- **Check:** look at hair, hands and the frame bottom edge on a contact sheet before using the matte.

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

---

## 5. House rules for any edit

1. Never overwrite source media; render to a new path (b-roll and matte.py refuse to overwrite).
2. Look before claiming: extract frames (`ffmpeg -ss T -i f -frames:v 1 x.png`) or contact sheets at every
   cut, cutaway and graphic, and check audio sync, before saying it's done.
3. Cut from transcripts, not loudness. Word timestamps or it isn't a cut list.
4. Record source and license of every outside asset (`broll/SOURCES.md`). MMAudio weights are non-commercial;
   RVM is GPL-3.0 if you redistribute it in software (outputs are yours).
5. Say plainly when a tool can't run in the current environment, and name the fallback. Never simulate a render.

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
| Install MMAudio / ACE-Step / Egyptian ASR (on demand, picks CUDA or CPU PyTorch) | `scripts/install-ml.sh mmaudio\|acestep\|asr\|all` |
| Make the skills available in every project on this machine | `scripts/bootstrap.sh --global` |
| Re-copy skills from `vendor/` into `.claude/skills/` | `scripts/sync-skills.sh` |
| Move pins to upstream HEAD (all or named; `raea-cli` = raea binary) | `scripts/update-tools.sh [name ...]`, review `git diff`, commit |
| Add a repo | add a line to `tools/repos.tsv` (`name url commit role`), run bootstrap, add a `copy` line in `sync-skills.sh` if it ships a skill, add a card here |

The SessionStart hook (`.claude/hooks/session-start.sh`) runs bootstrap synchronously: well under a minute on a
fresh container (the Editing environment's setup script has usually done the clones already), about 0.1 s when
everything is in place. It puts `rea-video` and `raea` (`~/.local/bin`) on PATH for the session.
