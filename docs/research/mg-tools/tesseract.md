# Tesseract (`tsrct` 0.10.0): motion-graphics spike

**Bottom line:**
- **What it handles:** Tesseract installed and rendered all five TOB tests on this laptop. It covers the 2D ladder, 3D card and title, counting number, Arabic (2D and 3D), alpha export and person-occlusion compositing. Everything stays editable as native layers.
- **Two network blocks:** the corporate DNS sinkholes the CDN Tesseract uses for its downloadable models (`captions-cdn.xyz` → `sinkhole.paloaltonetworks.com`). As a result:
  - the built-in `personMatte` doesn't work here;
  - the path-tracer denoiser doesn't download.

  Workarounds tested: an external matte, and `--no-denoise` with more samples.
- **Quality ceiling:** real frosted glass and glossy metal need the path tracer, which costs 3–4 s per frame (a 3 s clip took 4.6 min). Raster is fast but gives flat metal and clear, unblurred glass.
- **Licence:** free for a business under US$1M annual revenue. Telemetry is on by default.

Renders: `C:\Users\p001067m\video-research\mg-spikes\tesseract\` (outside the repo; Jeff footage used for internal tests only).
Build scripts: `...\tesseract\work\build_{a,b,c,d,d3,e}.py`. They generate action batches for `tsrct project apply`.

**Skipped steps:**
- **Critic rounds:** the Tesseract skills require "critic rounds" (two independent critics, at least 8.5/10, up to three rounds) before delivery. I **skipped these for this spike**; none of the renders below went through them.
- **No visible sound:** sound design was also skipped.

---

## 1. What I tried and what rendered

### Install (Windows, user-level)

Steps, following `.claude/skills/tesseract-video/references/install-cli.md`:

- **Version:** `0.10.0`, from `cli-version.txt`.
- **Download:** `Invoke-WebRequest` of the two release assets from `https://github.com/mirage-hq/tesseract/releases/download/v0.10.0/`:
  - `tesseract-0.10.0-windows-x86_64.zip` (200,095,337 bytes, 29 s);
  - `tesseract-0.10.0-windows-x86_64.zip.sha256`.
- **Hash check:** the `.sha256` file has `e2f90c38…9d6db8`, and `(Get-FileHash … -Algorithm SHA256).Hash` gave `E2F90C38…9D6DB8`. **They match.**
- **Extract and install:**
  - `Expand-Archive`;
  - `powershell -ExecutionPolicy Bypass -File …\tesseract-0.10.0-windows-x86_64\install.ps1` printed `Installed: C:\Users\p001067m\AppData\Local\Tesseract\bin\tsrct.cmd`;
  - `"%LOCALAPPDATA%\Tesseract\bin\tsrct.cmd" --version` printed `tsrct 0.10.0 (a002dfd4742fa62ffbc5e4f5943136ce9a7a7f3b)`.
- **No blocks:** no SmartScreen, antivirus or policy block appeared. The CLI was launched from PowerShell, not Explorer. The bundle is unsigned.
- **3D support:** this build includes it (`project schema createFxScene3DLayer` resolves). `fxSchemaVersion` is 97.

### Workflow used

1. `project create` makes a 1080×1920, 3 s document.
2. `project import-font` / `import-video`.
3. `project apply --actions x.json` applies one atomic batch of schema-checked actions.
4. `filmstrip` / `preview` to look at it, then `export`.

Field names came from `tsrct project schema NAME…`. All batches applied with `"warnings":[]`, and the first attempt was accepted every time.

The PNG `preview` has a real alpha channel: background pixel `(0,0,0,0)`, card pixel opaque.

### (a) 3D onyx card + Bebas "WARRIORS" + counting number (Jeff card #7) → can do

**Location:** `a_card/` (`a_card.tsrct`, `filmstrip.png`, `still_2500.png`, `a_card_overlay.mov`, `prores_over_footage_f75.png`).

**Scene3D layer:**
- perspective camera, 39.6° horizontal, at z = −1500, so z = 0 maps 1 scene px to 1 screen px;
- parallel key light;
- `Group3D` containing:
  - a box card 820×540×30 with a 3 px bevel (square-ish corners);
  - an emissive Triple Red accent bar;
  - an extruded `Text3D` "WARRIORS" in Bebas Neue.
- The group's `rotationY` is keyed from −88° to 0° over 0.8 s with ease-out (`cubicBezier 0.2,0,0.2,1`): no overshoot.

**Counter:**
- A 2D Bebas text layer using `editFxTextProperty` → `textContent` keyframes with `hold` easing.
- It counts "EGP 0" → "EGP 1,500" with an ease-out curve, one key per frame (36 keys).
- This is the native way to count. Text has no numeric "counter" animator, and a 3D text's string can't be keyed, so the number is 2D. It aligns with the card because the card settles at z = 0.

**What I saw:** in `still_2500.png` the card is edge-on at 0.0 s and turns in calmly. The title is crisp Bebas. The counter reads 870 → 1,390 → 1,500 in the filmstrip.

**Export:** `export --format prores --fx-solo main:20` (group = scene + counter) produced:
- ProRes 4444, `yuva444p12le`, 90 frames;
- render 0.072 s/frame; **wall 29.9 s** (mostly ProRes encode and startup).

Overlaid on footage with ffmpeg in `prores_over_footage_f75.png`: the alpha is clean.

**Notes:**
- In raster, `coverage` < 1 does nothing unless the material's `alphaMode` is `"blend"`. I found this later; the (e) build uses it.
- Emissive red reads as `#FF1713`, not `#E10600`. Lower `emissiveStrength` to hit the exact brand red.

### (b) 3D medal "#1" in onyx/red/chalk (Jeff card #21) → can do with work

**Location:** `b_medal/` (`filmstrip.png`, `raster_1500.png`, `pt64_1500.png`, `overlay_on_onyx_f60.png`, `b_medal_overlay.mov`).

**Build:**
- cylinder disc with an onyx clearcoat face;
- steel torus rim;
- extruded `#1` in Bebas: chalk metal front, red metal sides, 3 px bevel;
- red and onyx ribbon boxes;
- off-screen emissive softbox;
- `glow` effect on the layer.

**Motion:** spins in from −150° with scale 40→100 %, ease-out, no overshoot, then a slow 12° drift.

**Export:** raster ProRes, 0.104 s/frame, **wall 40.2 s**.

**What I saw:**
- **Raster:** metal reads flat and grey. The skill warns about this: metal needs something to reflect.
- **Path tracer:** `preview --renderer path-tracer --samples 64 --no-denoise` took 41.6 s and gives the rim proper chrome highlights. The look is acceptable but not yet Jeff's glossy gold medal.
- **To get closer:** an HDRI environment (`setFxScene3DWorld` with an imported `.hdr`), better softboxes, and path-traced export.

### (c) 2D level ladder WARRIORS / SPARTANS / LEGENDS → can do

**Location:** `c_ladder/` (`filmstrip.png`, `still_2500.png`, `c_ladder_overlay.mov`).

**Build:**
- Three groups, each with a rect panel (square corners, 0 px), a 14 px accent bar, a Bebas title, and a "LEVEL 0x" tag.
- LEGENDS is the Triple Red row.
- Rows build upward (WARRIORS first), staggered 180 ms.
- Each row uses the TOB `motion.enter` token: Y −50→0 px, opacity 0→100, and a `gaussianBlur` animated 8→0 px via `setFxAnimator` on an `effectParameter` target. All over 350 ms with ease-out and no overshoot.

**What I saw:** the blur-in is visible in the filmstrip tiles at 0.3–0.7 s, and the settled layout is clean.

**Export:**
- render 0.0067 s/frame; **wall 35.9 s**, which is almost all ProRes 4444 encoding.
- Output is 84 frames, not 90: see caveats on solo export windows.

### (d) Arabic (Cairo 900) + Bebas → works, shaping and RTL correct

**Location:** `d_arabic/` (`tesseract_2000.png`, `chrome_reference.png`, `filmstrip_in.png`, `tesseract_with3d_2000.png`).

**Fonts:** Cairo came from `raw.githubusercontent.com/google/fonts/main/ofl/cairo/` (OFL). I imported it two ways:
- the **variable** font: import reports instances, including `Cairo/Black` (wght 900), so use `fontFamily "Cairo", fontStyle "Black"`;
- a **static 900 instance** I made with `fontTools.varLib.instancer`: family `"Cairo Black"`.

**Lines:**
- "أقوى نسخة منك" in both fonts;
- mixed bidi "انضم إلى WARRIORS";
- Arabic-Indic digits "١١١ يوم في الجيم" in red;
- Bebas "WARRIORS".

**Result:**
- **2D:** the Tesseract render matches a headless-Chrome reference with the same font files, line for line:
  - letters join correctly;
  - lines run right-to-left;
  - the Latin word sits on the left of the mixed line;
  - the digits sit on the right.

  Only vertical metrics differ by a few px.
- **Animation:** shaping holds during the rise-in.
- **3D:** an extruded `Text3D` "محاربين" in Cairo Black on the rotating card also shapes correctly.

### (e) Composite over footage + person matte → can do with work

**Location:** `e_composite/`. Footage: a 3 s internal test cut from card #7, `RubpsN9VHM4.mp4` @ 28.0 s, re-encoded to `jeff_clip.mp4`. The synthetic clip has no person, so I couldn't use it for the matte.

**1. Built-in `personMatte`: blocked.**
- **Setup:** `e.tsrct` with a video copy that has the `personMatte` effect, used as a luma track matte.
- **Exact error from `preview`:**

  ```
  Error: cannot download the person segmentation model (personMatte) (models/mediapipe_selfie_general.burn-0.21.0.bpk): bundled-asset fetch failed after 3 attempts: fetch https://captions-cdn.xyz/jerboa/models/mediapipe_selfie_general.burn-0.21.0.bpk failed: ... Dns Failed: resolve dns name 'captions-cdn.xyz:443': No such host is known. (os error 11001). Retry with network access
  ```

- **Cause:** `Resolve-DnsName captions-cdn.xyz` returns a CNAME to `sinkhole.paloaltonetworks.com`, which is a corporate security block.
- **Not bypassed.** Getting this working needs an IT allow-list for `captions-cdn.xyz`, or another network.

**2. External matte + native track matte: works.**
- **Matte:** generated with rembg `u2net_human_seg` in the existing `roto` venv, on CPU (onnxruntime CUDA didn't load), 80 s for 90 frames.
- **Model download:** Python `urllib` failed with `CERTIFICATE_VERIFY_FAILED`, so I fetched the model with `Invoke-WebRequest` from GitHub releases into `~\.u2net` (176 MB).
- **In Tesseract:** imported as a video and used with `setFxLayerTrackMatte mode:"luma"` on a copy of the footage above the card.

**Results:**
- **`e4_onyx.tsrct`:** test (a)'s card in semi-transparent onyx (`alphaMode:"blend"`, coverage 0.85) over the footage.
  - Jeff's arm, wrap and shoulder correctly occlude the card and the counter (`e4_filmstrip.png`, `e4_export_f45.png`).
  - Full MP4 export: render 0.117 s/frame, **wall 17.4 s for 90 frames**.
- **Real frosted glass (`e3_pt.tsrct`):**
  - Glass over a transparent background renders as opaque coverage, so the footage has to be **inside** the 3D scene. I put it on an unlit backdrop plane textured with the Video layer (`texture.source {type:"layer", layerId:5}`).
  - Card material: transmission 1, roughness 0.35, IOR 1.45, slab, smoky attenuation.
  - The path tracer gives a convincing dark frosted-glass card with a soft bevel highlight (`e3_pt64_1500.png`). The first white-glass try blew out to milky white: `e2_pt64_1500.png`.
  - In raster, the same glass is just clear: no blur, title washed out (`e2_raster_1500.png`).
  - The denoiser also comes from the sinkholed CDN:

    ```
    Error: cannot download the path tracer's denoiser weights (models/oidn_rt_hdr_alb_nrm.oidn-2.5.1.tza) ... Retry with network access, or render with --no-denoise
    ```

    I used the CLI's own `--no-denoise` with `--samples 64`.
  - **Path-tracer timing:**

    | Run | Time |
    |---|---|
    | 15-frame segment (`e3_pt_segment.mp4`) | 4.10 s/frame render, 69.6 s wall |
    | Full 90-frame export (`e3_pt_full.mp4`) | 3.00 s/frame render, **277 s wall**; still `e3_pt_full_f20.png` |

---

## 2. Verdict per Jeff element

| Jeff element | Verdict | Evidence |
|---|---|---|
| 3D card rotating in + extruded title (#7) | **Can do** | (a): raster, 0.07 s/frame, native editable `Scene3D` |
| Counting number (#7) | **Can do** | (a): `textContent` hold keyframes generated by script; any easing |
| Frosted-glass look (#7) | **Can do with work** | (e): needs path tracer + footage inside the scene, 3–4 s/frame (277 s for 3 s). It can't be a transparent overlay because glass alpha is coverage. Raster glass shows no blur. |
| Graphic behind the person (#7 rotoscope) | **Can do with work** | Built-in `personMatte` blocked by the corporate DNS sinkhole. External matte + native luma track matte works (e4). |
| 3D medal "#1" (#21) | **Can do with work** | (b): geometry, bevelled 3D text and motion are fine. A glossy metal look needs HDRI/path tracer; raster looks flat. |
| Level ladder / stacked rows (2D) | **Can do** | (c): square corners, staggered calm drop-in with blur, ProRes alpha |
| Arabic text (Cairo 900) | **Can do** | (d): shaping, RTL, bidi and Arabic digits match Chrome; also works in 3D `Text3D` |
| Glow (TOB colours) | **Can do** | `glow` layer effect used on (b) |

---

## 3. Integration

**How output joins a reel:**
- **Transparent overlay:** `tsrct export --format prores --fx-solo main:<layerOrGroupId>` gives a **ProRes 4444 MOV with alpha** (`yuva444p12le`). This works on Windows, even though the docs phrase it as "on macOS". Verified by compositing over onyx and over the footage with ffmpeg.
- **Full composite:** `tsrct export` gives an **H.264/AAC MP4**. Default 1080p/30; `--resolution 720p|1080p|4k`, `--fps N`; HEVC HDR with `--hdr`. The footage can live inside the project as native layers.
- **Not available:** WebM-with-alpha. There's no PNG-sequence export either (only single-frame `preview` PNGs, which keep alpha).
- **Segments:** use `--start-ms` / `--duration-ms`, or `--start-frame` / `--frame-count`.

**Render speed at 1080×1920 / 30 fps (RTX 2000 Ada):**

| Job | Render (CLI-reported) | Wall clock, 90 frames |
|---|---|---|
| (c) 2D ladder → ProRes 4444 | 0.007 s/frame | 35.9 s (84 frames; ProRes encode dominates) |
| (a) raster 3D card + counter → ProRes 4444 | 0.072 s/frame | 29.9 s |
| (b) raster 3D medal → ProRes 4444 | 0.104 s/frame | 40.2 s |
| (e4) raster card + footage + matte → MP4 | 0.117 s/frame | 17.4 s |
| (e3) path-traced frosted glass + footage → MP4, 64 spp, no denoise | 3.0–4.1 s/frame | **277 s** (15-frame segment: 69.6 s) |
| Path-tracer single `preview`, 64 spp | 17–42 s | includes shader compile / scene build |
| Filmstrip (8 tiles, 3D raster) | ~1.1 s/tile | ~15 s |

Full 90-frame path-traced export (`e3_pt_full.mp4`):
- **Command:** `export --renderer path-tracer --samples 64 --no-denoise`.
- **Result:** `renderSecondsPerFrame` 3.00, **wall 277 s (4.6 min) for 3 s of video**, about 0.33 fps.
- **Output:** H.264 MP4, 1080×1920, 90 frames.
- **Still:** `e_composite/e3_pt_full_f20.png` shows the smoky frosted card rotating in behind Jeff's arm, with no visible noise after H.264.
- **Estimate:** a 60 s reel with frosted cards on screen for about 15 s would take about 22 min of path-tracing. Only the Scene3D frames that changed are re-rendered after an edit, thanks to the frame cache.

**GPU use:** yes, on the NVIDIA card. During raster export `nvidia-smi` showed utilisation peaking at 99 %. During path tracing it peaked at 100 % with up to 4.7 GB VRAM. Rendering uses Vulkan/wgpu, and ray queries are `auto`.

**Fonts:**
- Bebas Neue (`design/tripleonebars/fonts/BebasNeue.ttf`) imports and renders correctly in 2D and 3D.
- Cairo works both as the variable font (`fontStyle "Black"`) and as a static 900 instance.
- **Embedded fonts:** fonts are packaged inside the `.tsrct`. The CLI warns: "only share or upload it when its license permits redistribution". All four fonts are OFL, so this is fine.

---

## 4. Install footprint and licence

### Footprint

| Item | Size / location |
|---|---|
| Download | 200 MB zip, deleted after install (left under `mg-spikes\tesseract\dl\`) |
| Installed CLI | **403 MB** in `%LOCALAPPDATA%\Tesseract\public-cli\0.10.0-x86_64\` plus the `bin\tsrct.cmd` shim |
| Install method | User-level; no admin rights, PATH change, Node or Python needed |
| Frame cache | `%LOCALAPPDATA%\Tesseract\cache\` (10.7 MB after these tests). Keeps slow Scene3D frames; capped at 100 GiB; unused images are removed after a day. `--no-frame-cache` turns it off. |
| Models | Would be downloaded into the cache on first use; all blocked here |
| Extra for my matte workaround | `~\.u2net\u2net_human_seg.onnx`, 176 MB (rembg, not Tesseract) |
| Project files | Small: 0.05 MB for graphics only, ~2 MB with the 3 s clip embedded |

### Licence

Source: `.claude/skills/tesseract-video/UPSTREAM-LICENSE`, "TESSERACT Plugin – Terms and Conditions", Mirage US LLC, last updated September 21, 2026. It's proprietary and free of charge, not open source.

- **Grant (§2.2.1):** "non-exclusive, limited, worldwide, non-transferable, nonsublicensable, freely revocable, royalty-free, fully paid-up license … for your own personal, nonprofit, educational, governmental, professional, and commercial purposes … All Permitted Use, including professional and commercial use, is also subject to the revenue-based eligibility requirements in Section 2.2.3."
- **Revenue clause (§2.2.3), quoted:**
  > "**Revenue Threshold for Commercial Use.** The license granted under these Terms does not authorize Commercial Use of the Tesseract Plugin by or on behalf of a Covered Business unless a separate written agreement executed by Mirage expressly authorizes that use.
  >
  > "**Covered Business**" means a for-profit business, including a sole proprietorship, whose Annual Revenue equals or exceeds US$1,000,000.
  >
  > "**Annual Revenue**" means worldwide gross revenue from all business activities during the immediately preceding twelve months, calculated before deducting operating expenses and aggregated across the business and all entities that control, are controlled by, or are under common control with it …
  >
  > "**Commercial Use**" includes use in connection with business operations, internal development, testing, evaluation, marketing, paid services, and commissioned client work …
  >
  > Eligibility is determined by the businesses undertaking or commissioning the work, not by an individual account or intermediary used to perform it."
- **Output ownership (§2.2.4):** "you own all rights in and to (i) any content you create as a result of your use of the Tesseract Plugin … (the "Output")". Output made under a valid licence stays usable even if eligibility changes later (§2.2.3, last paragraphs).
- **Restrictions:**
  - no competing product (§2.2.2);
  - no reverse engineering, decompiling or modifying (§3.1.1(m));
  - an Acceptable Use Policy applies;
  - Mirage can change the terms, and terminate with 30 days' notice or immediately on breach (§13.2);
  - New York law, with binding arbitration and a class-action waiver (Schedule A);
  - liability capped at US$100.
- **Data (§7.1):** "Mirage does not collect any personal information … and the Tesseract Plugin does not transmit any Input or Output to Mirage."
- **Telemetry** (`references/telemetry.md`; checked with `tsrct telemetry status` → `{"enabled":true,"retired":false}`):
  - **On by default.** Only `project.create`, `export`, `preview` and `filmstrip` send start/finish events.
  - Data sent: command, CLI version, OS, architecture, optional attribution, random event/run/install IDs, success/failure and duration.
  - "No prompts, contents, filenames, paths, raw arguments, or error text are sent."
  - Turn off with `tsrct telemetry disable`. I **left it unchanged**; that's the user's call.

**What this means for TOB:**
- **Eligibility:** TOB, a small Egyptian gym with annual revenue under US$1M across any group it belongs to, is **eligible for free commercial use**, including this testing and evaluation.
- **Re-check:** eligibility must be re-checked if revenue grows, and Mirage can ask for written confirmation of it.
- **Caveat — the Parsons laptop:** if this work were ever treated as "by or on behalf of" Parsons, Parsons is far above the threshold, and Commercial Use (explicitly including "testing, evaluation") would need an enterprise agreement. The TOB work must be clearly TOB's own, not commissioned or directed by the employer. Worth confirming with the user and, if needed, Parsons IT/legal.

---

## 5. Problems and caveats

1. **Corporate DNS sinkhole on `captions-cdn.xyz`** (Palo Alto). It blocks every on-demand model:
   - `personMatte`, and very likely `depthMatte`;
   - the path-tracer denoiser.

   Tesseract was the only tool in this spike that needed it. Workarounds: an external matte (rembg/SAM in the roto venv, or RVM) via track matte, and `--no-denoise` with more samples. An IT allow-list would enable the native path. The block also suggests the security vendor categorises the domain as risky; worth asking IT before requesting an exception.
2. **Frosted glass can't be an alpha overlay.** Rendered glass alpha is coverage, so the footage must be inside the scene and Tesseract must render the final composite with the path tracer (about 4 s/frame). Raster glass has no blur. A raster "fake frost" (blurred footage copy matted by a second copy of the card) is possible but untested.
3. **Raster metal looks flat.** Glossy medals need an HDRI and/or the path tracer.
4. **Solo export trims to the target's window.** `--fx-solo` uses the selected group's active window. The ladder group started at 200 ms, so the MOV is 84 frames and begins 200 ms later than the project timeline. Keep overlay groups starting at 0, or offset them in the edit.
5. **ProRes 4444 encode is the bottleneck for simple 2D:** about 25–35 s per 3 s clip, versus 17 s for a full H.264 composite.
6. **Raster `coverage` needs `alphaMode:"blend"`.** Otherwise the material stays opaque without any warning.
7. **Counting numbers are 2D.** `Text3D` strings can't be keyed, so 3D counters would need visibility-switched copies.
8. **PowerShell gotchas** (also in the README):
   - `$t` and `$T` are the same variable;
   - stderr warnings such as the font-embedding notice show up as errors;
   - `>` redirection writes UTF-16. Use `cmd /c … >` to save `project schema` JSON.
9. **Skills workflow:** filmstrip reviews were done. Critic rounds, `evaluate --checks` (text-fit, scene3d framing) and sound were skipped for the spike.
10. **Untested:** footage HDR, audio/DAW features, `tsrct track` (2D point tracking, relevant for Jeff's world-tracked price tags) and the browser editor skill.
