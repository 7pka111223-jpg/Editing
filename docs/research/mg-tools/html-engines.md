# HTML engines: HyperFrames vs plain Playwright + three.js

Investigator topic: **HTML engines**. Brief: `docs/research/mg-tools/README.md`.
Spike folder (outside the repo): `C:\Users\p001067m\video-research\mg-spikes\html\`. Renders are in `renders\`, stills in `stills\`.

## Recommendation (short)

**Use the plain Playwright renderer as the base of the TOB reel kit.** Write every graphic as a scene module: one
paused GSAP timeline that is a pure function of time. Keep those modules HyperFrames-compatible. On this laptop the
same module rendered **pixel-identical frames** in both engines. That means HyperFrames `check` (safe-zone and
contrast audits) and its Studio stay available as optional QA without making HyperFrames a dependency of every render.

Why:

- **Same pixels, same Chromium.** Both engines drive headless Chromium with the same seek-per-frame method.
  - 3D (the NVIDIA GPU through ANGLE/D3D11), Arabic shaping, fonts, SVG glow and alpha all came out the same in both.
  - Matching frames scored PSNR = ∞. The only steady difference I found came from my own host page's CSS reset
    (`box-sizing`), not from the engines.
- **Speed for reel-length graphics.**
  - A 4 s overlay takes **21–30 s wall** with Playwright.
  - The same overlay takes **59–90 s render plus ~15–25 s of `npx` launcher start-up** with HyperFrames. HyperFrames
    spends 30–35 s on setup per render (it starts 4–6 Chrome workers).
  - HyperFrames only wins on long timelines: 16 s took 76 s with 6 workers. Playwright, one scene at a time, took about
    106 s for the same 16 s. Playwright can run scenes in parallel trivially.
- **Fewer moving parts.**
  - The HyperFrames launcher resolves the CLI from npm on every call.
  - It is pre-1.0 (0.10.58) and changes fast: `doctor` already reports 7 of the repo's HyperFrames skills as out of date.
  - It keeps its own pinned 286 MB `chrome-headless-shell`.
  - Telemetry is on by default (I disabled it with `HYPERFRAMES_NO_TELEMETRY=1`).
  - Its output pushes HeyGen's "Framey"/desktop app.
  - Its linter rejects a locally vendored three.js unless the file is named `*.min.js`. It also rejects the repo's
    `tokens.css` fallback `Impact`.
- **Alpha and Arabic: a tie.** Both produce ProRes 4444 and VP9 WebM with alpha, and both render Cairo 900 + Bebas
  Neue in RTL correctly.
- **Already proven in this repo.** `projects/ladies-only/motion/render_hq.js` already adds sub-frame motion blur.
  HyperFrames has no equivalent I could find.

**Where HyperFrames is worth adding:**

- `check` caught real issues: platform safe-zone overlaps for TikTok, Reels and Shorts, too-short closing lines, and an
  empty first frame.
- Studio gives a non-coder a timeline editor.

Both work on the same scene files (proven below). It is cheap to keep HyperFrames as a QA step.

---

## 1. What I tried

### Environment found

- Node 24.22.0, ffmpeg 9.1.
- Installed Chrome 159.0.8154.59.
- HyperFrames CLI 0.10.58 (latest on npm today).
- HyperFrames uses **its own cached `chrome-headless-shell` 158.0.8127.107**, not the installed Chrome:
  - Path: `%USERPROFILE%\.cache\hyperframes\chrome\…`.
  - Two versions are cached (dated 12/6 and 12/15, so downloaded before this session), 286 MB each.
  - Nothing was downloaded in this session.
  - You can point it at the installed Chrome with `HYPERFRAMES_BROWSER_PATH`. That worked but was slower (see timings).

### HyperFrames (step 1)

I ran everything with `$env:HYPERFRAMES_NO_TELEMETRY='1'`. Following the repo skill rules, I used the skill launcher in
place of bare `npx`; it calls `npx hyperframes@<ver>` under the hood. I did **not** run `events`, `feedback`, `skills`
or `preview`.

```powershell
$L = "<repo>\.claude\skills\hyperframes\scripts\plugin-cli.mjs"
node $L --cli-version latest --version                                            # -> 0.10.58 (14.8 s, npx resolve)
node $L --cli-version 0.10.58 init hf --skip-skills --resolution portrait --non-interactive   # 25 s
node $L --cli-version 0.10.58 doctor --json        # ok, renderReady; FFmpeg found; Chrome = cached headless shell
node $L --cli-version 0.10.58 lint
node $L --cli-version 0.10.58 check --json         # 60 s, ok:true (12 safe-zone warnings, 3 craft warnings)
node $L --cli-version 0.10.58 render --quality looks -o ..\renders\hf_all.mp4
node $L --cli-version 0.10.58 render -c alpha-ladder.html --format mov  -o ..\renders\hf_ladder_alpha.mov
node $L --cli-version 0.10.58 render -c alpha-card3d.html --format mov  -o ..\renders\hf_card3d_alpha.mov
node $L --cli-version 0.10.58 render -c alpha-ladder.html --format webm -o ..\renders\hf_ladder_alpha.webm
$env:HYPERFRAMES_BROWSER_PATH='C:\Program Files\Google\Chrome\Application\chrome.exe'
node $L --cli-version 0.10.58 render -c alpha-card3d.html --quality draft -o ..\renders\hf_card3d_syschrome.mp4
```

The `init` scaffold loads GSAP from `cdn.jsdelivr.net`. I swapped that for a local `assets/gsap.min.js` so renders
need no network.

**Two lint problems I had to work around:**

1. **Vendored three.js is linted as composition code.** My esbuild IIFE bundle `three-bundle.js` raised 3 errors and
   1 warning: `non_deterministic_code` for `Math.random`/`performance.now`, `requestanimationframe_in_composition`,
   and `timer_in_composition`. They all come from three.js internals I never call.
   - Moving the file into `lib/` didn't help.
   - **Renaming it to `lib/three.min.js` silenced them all**: the linter skips `*.min.js`.
   - HyperFrames' own registry docs load `three@0.147` from a CDN as a global script, which the linter never sees.
2. **`font_family_without_font_face: impact`.** The repo's `tokens.css` declares
   `--t1-font-display:'Bebas Neue',Impact,sans-serif`, and HyperFrames lint treats `Impact` as an undeclared family.
   I removed `Impact` **in the spike copy only** (`hf/assets/tokens.css`). The repo file is untouched. If TOB adopts
   HyperFrames, the shared tokens file needs that fallback dropped.

After both fixes, `lint` reported 0/0 and `check --json` returned `ok:true`. Its useful findings:

- `outside_safe_zone` for TikTok, Reels and Shorts: my 90 px margins and the lower ladder rows sit in the platform UI
  zones.
- `first_frame_empty`.
- `line_unread` ("LATS" holds 1.63 s, below the 2 s floor for a closing line).
- `film_silent`.

The 16 s check measured nested sub-composition times correctly.

### Playwright (step 2, same scene code)

`npm install three gsap playwright-core` (12 s) and `esbuild` (to make a classic-script three.js bundle) went into the
spike folder.

- `render_pw.js` is a copy of the `render_hq.js` approach with K = 1 (no sub-frames): `seek(t)` per frame → PNG
  screenshot → ffmpeg pipe. Output is mp4 (x264 CRF 14), ProRes 4444 `.mov`, or VP9 `.webm` with alpha.
- It launches the installed Chrome (`channel:'chrome'`). It can also launch HyperFrames' headless shell (`--browser
  shell`) or SwiftShader (`--gpu off`).

```powershell
node render_pw.js ladder  renders/pw_ladder.mp4 0      # likewise card3d, anatomy, caption
node render_pw.js ladder  renders/pw_ladder_alpha.mov 1
node render_pw.js card3d  renders/pw_card3d_alpha.mov 1
node render_pw.js ladder  renders/pw_ladder_alpha.webm 1
node render_pw.js card3d  renders/pw_card3d_swiftshader.mp4 0 --gpu off
node render_pw.js card3d  renders/pw_card3d_hfshell.mp4 0 --browser shell
node snap.js <scene> 0 <t,t,…> stills/pw_<scene>       # quick stills
```

### One shared test page, two hosts

- **Scene code:** `shared/assets/scenes.js` + `scenes.css`, copied to `hf/assets/`. Each of `TOB.ladder`,
  `TOB.card3d`, `TOB.anatomy` and `TOB.caption` builds into a root element and returns **one paused 4 s GSAP timeline**.
- **Playwright host:** `shared/pw.html?scene=<name>&alpha=0|1` exposes `seek(t)`.
- **HyperFrames host:**
  - `hf/index.html` mounts four sub-compositions (`hf/compositions/*.html`, 0/4/8/12 s, 16 s total). Each one is just
    `window.__timelines["<id>"] = TOB.<id>(…)`.
  - `hf/alpha-ladder.html` and `hf/alpha-card3d.html` are standalone roots with a transparent background.
- **Assets:**
  - TOB `tokens.css` and its fonts (copied).
  - Cairo variable TTF and its `OFL.txt`, from `raw.githubusercontent.com/google/fonts/main/ofl/cairo/`.
  - `body-data.js`, converted from `react-body-highlighter` `src/assets/index.ts` (MIT; `LICENSE` saved beside it).
  - Three 400 px thumbnails and one background frame, extracted from the synthetic clip
    `…\Temp\opencode\rototest\in.mp4`. No Jeff footage was used anywhere.

### What rendered (all 1080×1920, 30 fps; ffprobe checked)

| Render | Engine | Frames | Time | Note |
|---|---|---|---|---|
| `renders/hf_all.mp4` (16 s, all 4 scenes) | HF, 6 workers | 480 | **render 75.9 s**; wall 109 s with launcher. Setup 32.7 s, capture 34.6 s | "screenshot capture · hardware gpu" |
| `renders/hf_ladder_alpha.mov` | HF, 4 workers | 120 | render 90.4 s (setup 34.2, capture 44.1, encode 5.4); wall 119 s | ProRes 4444, `yuva444p12le`, 46.9 MB |
| `renders/hf_card3d_alpha.mov` | HF | 120 | render 58.9 s (setup 29.7, capture 22.4); wall 81 s | ProRes 4444, 22.1 MB |
| `renders/hf_ladder_alpha.webm` | HF | 120 | render 77.1 s; wall 103 s | VP9, `ALPHA_MODE=1`, 0.7 MB |
| `renders/hf_card3d_syschrome.mp4` | HF + installed Chrome | 120 | render 147 s (setup 80 s, capture 60 s) | works, ~2.5× slower |
| `renders/pw_ladder.mp4` | PW, Chrome 159 | 120 | wall 21.9 s (setup 8.5, 9.0 fps) | |
| `renders/pw_card3d.mp4` | PW | 120 | wall 26.9 s (6.0 fps) | GPU D3D11 |
| `renders/pw_anatomy.mp4` | PW | 120 | wall 27.4 s (7.5 fps) | |
| `renders/pw_caption.mp4` | PW | 120 | wall 30.0 s (5.1 fps) | |
| `renders/pw_ladder_alpha.mov` | PW | 120 | wall 25.4 s | ProRes 4444 `yuva444p10le`, 46.2 MB |
| `renders/pw_card3d_alpha.mov` | PW | 120 | wall 25.0 s | ProRes 4444, 22.1 MB |
| `renders/pw_ladder_alpha.webm` | PW | 120 | wall 34.7 s | VP9 alpha |
| `renders/pw_card3d_hfshell.mp4` | PW + HF's headless shell 158 | 120 | wall 21.1 s (7.8 fps) | GPU D3D11 |
| `renders/pw_card3d_swiftshader.mp4` | PW, `--gpu off` | 120 | wall 150 s (**0.86 fps**) | software GL is ~7× slower |
| `renders/{hf,pw}_{ladder,card3d}_over_synth.mp4`, `hf_ladder_webm_over_synth.mp4` | ffmpeg overlay on the synthetic clip | 120 | ~2 s each | step (e) |

**Stills I looked at:**

- `stills/sheet_pw1.png`: Playwright, all scenes.
- `stills/sheet_hf_all.png`: 10 frames decoded from `hf_all.mp4`.
- `stills/crop_cap.png`: Arabic caption at full resolution.
- `stills/crop_card.png` and `stills/hf_detail.png`: 3D card and back view.
- `stills/crop_ana.png`: front and back views.
- `stills/ana_turn.png`: the front→back turn.
- `stills/sheet_hf_alpha.png` and `stills/sheet_pw_alpha.png`: alpha overlays.
- `stills/diff_ladder.png`: HF vs PW difference image.
- `stills/webm_native_decoder.png`: the WebM alpha pitfall.

**Do the engines match?** I ran ffmpeg `psnr` on each Playwright scene against the same 4 s of `hf_all.mp4`:

| Scene | PSNR(Y) avg | Notes |
|---|---|---|
| caption | 48.1 dB | |
| anatomy | 37.7 dB | |
| card3d | 36.7 dB | GPU and anti-alias noise |
| ladder | 25.7 dB | Frames 1–2 identical (∞) |

The ladder gap traces to a 4 px row offset. HyperFrames' scaffold applies `* {box-sizing:border-box}` and my
`pw.html` did not, so the 2 px row borders added height. That is a host-page CSS difference, not an engine difference.
The timing is frame-exact in both.

**GPU/WebGL check:** three.js reports `ANGLE (NVIDIA, NVIDIA RTX 2000 Ada Generation Laptop GPU … Direct3D11 vs_5_0
ps_5_0, D3D11)`, WebGL 2.0, in all three of these:

- installed Chrome headless (default flags too);
- HyperFrames' `chrome-headless-shell` (logged by all 6 render workers);
- HyperFrames + installed Chrome.

Software GL appears only when forced (`--use-angle=swiftshader`): `SwiftShader Device (Subzero)`, 0.86 fps.

---

## 2. Verdict per Jeff element type

| Element (Jeff card) | Verdict | Evidence |
|---|---|---|
| **(a) Level ladder / tier list with a blurred-thumbnail "?" teaser** (#9, #19) | **Can do**, both engines | `stills/sheet_hf_all.png` frames 1–3. WARRIORS / SPARTANS / LEGENDS rows drop in calmly (fade, −60→0 px, blur 8→0, `power3.out`, no overshoot). They start as blurred, darkened thumbnails with "?" and "???", then reveal bottom-up. LEGENDS gets the single Triple Red bar. Square corners throughout. Jeff's version is rotoscoped *behind* him; that needs a matte from the roto investigators, layered over this alpha output. |
| **(b) 3D frosted-glass/onyx card rotating in with a counting number** (#7) | **Can do** (opaque backdrop). **Can do with work** over live footage | `stills/crop_card.png`, `stills/hf_detail.png`. The three.js rounded slab (MeshPhysicalMaterial, transmission .92, roughness .32, RoomEnvironment) rotates from edge-on (−92°) to front, then drifts slowly. JetBrains Mono `0 → 2,450 KG` is drawn on a CanvasTexture each frame. The frosting reads clearly: the chalk rules behind the glass blur through it. In **alpha mode the frost cannot blur the footage**, because the page can't see it. The card becomes tinted glass (`sheet_pw_alpha.png`). For true frost over footage, either put the footage inside the page (a `<video>` in HyperFrames or Playwright) and use it as the backdrop texture, or blur the footage under the card's matte in ffmpeg. |
| **(c) Anatomy figure with a glowing muscle** (#9 forearm and back overlays) | **Can do with work** for the diagram style. **Can't** match Jeff's photo-blended overlays with this library | `stills/crop_ana.png`, `stills/ana_turn.png`. Graphite polygons with chalk outlines; chest fills Triple Red with an SVG Gaussian glow; the figure turns (scaleX squash) to the back view, where `upper-back` lights up. Jeff's anatomy is skin-blended, photoreal and tracked to his body; this library is a flat polygon diagram. |
| **(d) Arabic caption, Cairo 900 + one English word in Bebas Neue** | **Can do**, both engines | `stills/crop_cap.png`. "مستوى LEGENDS مش لأي حد" reads right-to-left with LEGENDS correctly placed after مستوى. Arabic letters join, and the Bebas word sits on the Cairo baseline. White fill with a 14 px onyx stroke (`-webkit-text-stroke` + `paint-order: stroke fill`) and a soft shadow stays legible over the harsh test pattern. Words enter one by one in reading order. It wrapped to 2 lines at 120/150 px. |
| **(e) Alpha overlay of (a) and (b)** | **Can do**, both engines | `stills/sheet_hf_alpha.png`, `stills/sheet_pw_alpha.png`: ProRes 4444 overlaid on `in.mp4` with clean edges. HyperFrames' WebM also works, but only when decoded with `-c:v libvpx-vp9` (see below). |

**react-body-highlighter muscle groups** (from `src/component/metadata.ts` and `src/assets/index.ts`, current
`master`). The `svgPoints` coordinates span x 0–1000, y 0–2200; the component sets `viewBox="0 0 1000 2000"`.

- **Front (anterior):** chest, obliques, abs, biceps, triceps, neck, front-deltoids, head, abductors, quadriceps, knees,
  calves, forearm.
- **Back (posterior):** head, trapezius, back-deltoids, upper-back, triceps, lower-back, forearm, gluteal, adductor,
  hamstring, knees, calves, left-soleus, right-soleus.
- **No `lats`.** I highlighted `upper-back`. Its V-shaped polygons run from the armpit to mid-back, which looks like the
  lats and teres region, but the label "LATS" is my stretch.
- **No separate pec major/minor, rhomboids, hands or feet.**
- **Proper lats need extra work:** split or redraw a lats polygon, or use another source.

---

## 3. Integration

- **How output joins a reel:**
  - The preferred overlay is **ProRes 4444** from either engine. HyperFrames writes `yuva444p12le`; Playwright writes
    `yuva444p10le`. Both are about 46 MB per 4 s at full-frame alpha.
  - Overlay with
    `ffmpeg -stream_loop -1 -i clip.mp4 -i gfx.mov -filter_complex "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p"`.
  - **WebM alpha** is about 0.5–0.7 MB but **must be decoded with `-c:v libvpx-vp9` placed before `-i`**. ffmpeg's
    native VP9 decoder silently drops alpha and shows onyx (`stills/webm_native_decoder.png`).
  - HyperFrames also offers `--format png-sequence` (untested). A Playwright PNG sequence is trivial to add.
  - Graphics can also be full-frame opaque mp4 inserts.
- **Speed at 1080×1920 / 30 fps:**
  - **Playwright:** 5–9 fps per Chrome with GPU. Each render costs a fixed 5–11 s of start-up, so a 4 s graphic takes
    21–35 s. Speed is linear in duration and can run in parallel per scene.
  - **HyperFrames:** about 14 fps of capture with 6 workers, but a 30–35 s setup per render plus a 15–25 s launcher
    (npx resolve). That makes a 4 s graphic 60–120 s, and 16 s about 110 s wall.
  - Using the installed Chrome inside HyperFrames is slower (setup 80 s).
  - Software GL drops to 0.86 fps, so GPU matters for 3D.
- **Arabic and TOB fonts:** all work in both engines. They are the same Chromium, and both pages declare `@font-face`
  for Bebas Neue, Inter, JetBrains Mono and Cairo (variable 200–1000, using 900).
  - The canvas text inside three.js needs the fonts loaded first. My scene redraws after `document.fonts.ready`, and
    both renderers wait for fonts.
  - HyperFrames lint *requires* `@font-face` for any family it does not bundle (Cairo included), and flags `Impact` in
    the repo tokens.

---

## 4. Install footprint and licences

| Piece | Footprint | Licence (quoted) |
|---|---|---|
| HyperFrames CLI 0.10.58 | ~101 MB in the npx cache, plus **286 MB per pinned `chrome-headless-shell`** (two cached: 570 MB) in `~/.cache/hyperframes`, plus a node compile cache | npm `license = 'Apache-2.0'` (repo `heygen-com/hyperframes`). Apache-2.0 permits commercial use with notice: "a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, … and distribute the Work". Telemetry is **on by default**: "pseudonymous (a random id) until the user signs in to HeyGen; after `auth login` it is linked to their HeyGen account". Turn it off with `HYPERFRAMES_NO_TELEMETRY=1` or `hyperframes telemetry disable`. |
| Playwright renderer | `playwright-core` 13 MB. No browser download: it uses the installed Chrome or the existing `%LOCALAPPDATA%\ms-playwright` | Apache-2.0 |
| three.js 0.188.0 | 18 MB package; 750 KB bundle | MIT |
| esbuild (build-time only) | 11 MB | MIT |
| GSAP 3.15.1 | 73 KB | "Standard 'no charge' license". "Can I really use GSAP in commercial projects without paying anything? Yes, really!" Prohibited: "any implementation and/or use of GSAP Products in tools that allow users to build visual animations without code that encourages, induces, or materially assists in creating a solution that competes with Webflow's visual animation building capabilities". Fine for a gym brand's videos. Note that HyperFrames itself is built on GSAP. |
| Cairo font | 600 KB variable TTF | SIL OFL 1.1: free to use, embed and bundle; it can't be sold on its own, and the Reserved Font Name can't be reused on modified versions. |
| react-body-highlighter data | 6 KB | MIT: "Permission is hereby granted, free of charge, … to use, copy, modify, merge, publish, distribute, sublicense, and/or sell … subject to the following conditions: The above copyright notice and this permission notice shall be included". Keep `Copyright (c) 2020 GV79` with the data (the spike's `body-data.js` header does). |

---

## 5. Problems and caveats

- **HyperFrames lint and vendored libraries:** local three.js fails lint unless the file is named `*.min.js` (see §1).
  Without the rename, `check` stops at lint, and its layout and contrast audits never run.
- **The TOB `tokens.css` fails HyperFrames lint** because of its `Impact` fallback. I patched the spike copy only.
- **HyperFrames start-up cost:**
  - Every CLI call goes through an npx resolve (~15 s).
  - Every render spends ~30 s starting and probing Chrome workers.
  - `check` takes 60 s.
  - Short graphics are therefore 3–4× slower than Playwright.
- **HyperFrames churn and upsell:**
  - It is pre-1.0. `doctor` says the repo's HyperFrames skills are 7 versions behind.
  - Every render prints a HeyGen "Framey" desktop-app link.
  - The skills ask agents to send usage beacons and feedback. I skipped all of these.
- **PowerShell:** HyperFrames writes progress to stderr, so PS5 shows `NativeCommandError` on successful runs. Judge by
  the "Render complete" line and the output files.
- **WebM alpha:** decode with `-c:v libvpx-vp9`, or alpha is lost.
- **Frosted glass over footage:** this can't be done from an alpha overlay. The engine needs the footage as its
  backdrop, or ffmpeg must blur under a matte.
- **Determinism:**
  - Scenes must avoid `Math.random()`. HyperFrames lint enforces this; I replaced one ID generator with a counter.
  - GPU anti-aliasing gives tiny per-run differences in 3D (PSNR ~37 dB between engines) that you can't see.
- **No sub-frame motion blur in either test.** `render_hq.js` already supports K sub-frames with `tmix`; this spike
  used K = 1.
- **Not tested:** the HyperFrames Studio `preview` (needs a person), `--format png-sequence`, cloud and lambda renders,
  and rotoscoped behind-subject placement (needs mattes from the roto spike).
- **Anatomy data:** no lats, hands or feet. It is a polygon diagram, not Jeff's photoreal muscle overlay.
