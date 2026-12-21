# Motion-graphics tool investigation: shared brief

Goal: find out, by **rendering real tests on this laptop**, which tools in this repo can replicate the motion
graphics in Jeff Nippard's top Shorts, restyled for TripleOneBars (TOB).

**Sources:**
- Evidence: `docs/research/shorts-fitness-sports/jeff-nippard-editing-report.md` and `cards/*.md`.
- Design this feeds: `docs/superpowers/specs/2026-12-21-tob-reels-design.md`.
- Each investigator writes one report here: `docs/research/mg-tools/<topic>.md`.

## Environment (Windows 11 laptop, PowerShell 5)
- **Repo:** `C:\Users\p001067m\OneDrive - Parsons Corp\Desktop\Opencode\Editing Repo`.
- **Machine:** NVIDIA RTX 2000 Ada (8 GB), 64 GB RAM. Node 24, Python 3.12, ffmpeg 9.1, Chrome at
  `C:\Program Files\Google\Chrome\Application\chrome.exe`.
- **Git Bash:** `%LOCALAPPDATA%\Programs\Git\bin\bash.exe`.
- **Network (corporate):**
  - **Blocked:** Hugging Face.
  - **Reachable:** GitHub (releases and raw), npm, PyPI, `download.pytorch.org`, Google storage (MediaPipe
    models), `cdn.playwright.dev`, `openaipublic.azureedge.net`.
  - **yt-dlp** needs `--compat-options no-certifi`; Python `urllib` may need the Windows certificate store.
  - Never bypass blocks, SmartScreen or security prompts. If something is blocked, report the exact error.
- **Transient errors:** `0xC0000142` (process failed to start) and `WinError 10013`. Retry once.
- **PowerShell 5:** it wraps native stderr as errors and may report exit code 1 on success. Judge by output and
  files. PowerShell variable names are case-insensitive (`$t` and `$T` are the same variable).
- **Existing venvs:**
  - `vendor\.venvs\roto\Scripts\python.exe`: torch 2.11 CUDA, SAM 2.1, rembg, onnxruntime, Pillow, numpy,
    fonttools.
  - `vendor\.venvs\rea-video\Scripts\python.exe`: opencv.

  Install anything new into **a new venv** under `vendor\.venvs\<name>`, or a tool's own install folder under
  `%LOCALAPPDATA%`. Don't modify the existing venvs.

## Test footage (internal tests only)
- **Location:** Jeff Nippard's Shorts at `C:\Users\p001067m\video-research\shorts-fitness\videos\<id>.mp4`.
  Card numbers map to IDs in `docs/research/shorts-fitness-sports/manifest.csv`.
- **Use:** only for technical tests. Never commit them, never copy them into the repo, and never deliver a render
  that contains them.
- **Synthetic clip:** `C:\Users\p001067m\AppData\Local\Temp\opencode\rototest\in.mp4`, with its matte
  `matte.mp4`.
- **Renders:** write them to `C:\Users\p001067m\video-research\mg-spikes\<topic>\` (outside the repo).

## TOB style (the target look)
- **Tokens and fonts:** `design/tripleonebars/tokens.json`, `tokens.css`, and `fonts/` (`BebasNeue`, `Inter`,
  `JetBrainsMono` as `.ttf` and `.woff2`). Cairo 900 for Arabic isn't bundled yet. If you need it, fetch the OFL
  variable font from `https://raw.githubusercontent.com/google/fonts/main/ofl/cairo/` into your spike folder.
- **Colours:** Triple Red `#E10600` is the only accent. Bases are onyx `#0A0A0A` and chalk `#F4F4F4`.
- **Type:** Bebas Neue for display, always uppercase.
- **Shape:** square corners (0–4 px).
- **Motion:** calm, no overshoot.
- **Glows:** allowed when needed, in TOB colours only.
- **Brand data:** the levels are WARRIORS, SPARTANS and LEGENDS (always English). The handle is @tripleonebars.
- **Frame:** 1080×1920, 30 fps.

## Every report must contain
1. **What you tried**, with exact commands, and **what rendered**: paths, timings, and a still you looked at
   yourself.
2. **Verdict per Jeff element type** you tested: can do / can do with work / can't, with evidence.
3. **Integration:**
   - how its output joins a reel: alpha ProRes 4444, WebM alpha, or a PNG sequence over the footage;
   - render speed at 1080×1920 / 30 fps;
   - whether Arabic and the TOB fonts work.
4. **Install footprint and licence terms** that matter for a small Egyptian gym brand (quote the licence text).
5. **Problems and caveats.**

Don't edit any existing repo file. Write only your report file and your spike folder. Don't commit.
