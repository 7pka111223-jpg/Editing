# raea (`0.1.17-rc4`): motion-graphics spike

**Bottom line:**
- **Install:** the pinned Windows x86_64 build installs without a remote script. It's a checksum-verified GitHub zip extracted to `%LOCALAPPDATA%\raea`. No SmartScreen, antivirus or policy block appeared.
- **What works on this laptop:** raea rendered three of the four tests on the RTX 2000 Ada:
  - (a) a metallic `#1` medal;
  - (b) a translucent onyx card with Bebas "SPARTANS" and a counter;
  - (c) Arabic in Cairo 900 with Bebas English. Arabic shapes and runs right to left correctly, including mixed Arabic and English on one line.

  Alpha output works (QuickTime Animation).
- **Matchmove (d) does not hold:**
  - **Gimbal and handheld shots:** on both Jeff gimbal clips, `raea track`'s COLMAP step registered only 2–12 frames. raea then fell back to a rotation-only solve, and the callout visibly slides off the wall.
  - **Subject occlusion:** the "subject in front of the 3D" feature fails on Windows (`raea-perceive` has no `track` command).
- **Known bug:** the post-render `spawn` bug from PLAYBOOK §4.6 reproduced on every full render: exit code 1 after a good file.
- **Licence:** FSL-1.1-ALv2. Using raea to make videos for TOB is a permitted purpose. Offering raea itself, or a competing render service, is not.

Renders: `C:\Users\p001067m\video-research\mg-spikes\raea\` (outside the repo). Compositions and scripts are in `...\raea\work\`; outputs are in `...\raea\work\out\`. Jeff footage was used for internal tests only.

**Skipped steps:**
- **Workspace and project:** I skipped the skill's step 0 (`raea workspace` / `raea project`, `brief.ts`, `raea context`). `raea workspace init` writes `raea.root` to the global git config, and the brief says to touch nothing outside the spike folder. Every composition ran as a bare `.tsx` in `...\raea\work\`.
- **Agent skills:** `raea skills install` was **not** run. It writes to `~/.claude/skills` and adds hooks.

---

## 1. What I tried and what rendered

### Install (Windows, user-level, no `irm | iex`)

- **Version:** `0.1.17-rc4`, from `tools/raea-version`. It has a Windows build. Newer releases exist (`v0.1.17`, `v0.2.0`, 13 Dec 2026), and they have Windows builds too.
- **Release list:** `https://api.github.com/repos/shinyobjectz/raea/releases`.
- **Download:**
  - **`curl.exe` fails:** it fails on this network with `schannel: CRYPT_E_NO_REVOCATION_CHECK (0x80092012)`. I did **not** bypass it with `--ssl-no-revoke`.
  - **`Invoke-WebRequest` works:**
    ```powershell
    $b='https://github.com/shinyobjectz/raea/releases/download/v0.1.17-rc4'
    Invoke-WebRequest -UseBasicParsing "$b/raea-0.1.17-rc4-windows-x86_64.zip.sha256" -OutFile ...
    Invoke-WebRequest -UseBasicParsing "$b/raea-0.1.17-rc4-windows-x86_64.zip" -OutFile ...   # 361,053,658 bytes, 32 s
    ```
- **Hash check:** `.sha256` = `6591301b5f9753d5f7b5820e9e629d66d0d2b87271f8c5f7d6c3f0619b27ba62`. `Get-FileHash -Algorithm SHA256` gave the same value. **They match.**
- **Extract:** `Expand-Archive ... -DestinationPath $env:LOCALAPPDATA\raea` took 104 s. Binary: `%LOCALAPPDATA%\raea\raea\bin\raea.exe`. `raea --version` printed `0.1.17-rc4`.
- **PATH:** not changed permanently. Each session prepended `$env:Path="$env:LOCALAPPDATA\raea\raea\bin;$env:Path"`.
  - **Caveat:** this shadows the system ffmpeg with raea's own LGPL ffmpeg build, which has **no `lavfi`**. Call the system ffmpeg by full path, or prepend raea only for the duration of a render.
- **Bundled files:** `bin\` holds `raea.exe` (445 MB), `raea-page-host.exe` (254 MB), `raea-rune-host.exe`, `raea-perceive.exe`, `ffmpeg.exe`/`ffprobe.exe` (LGPL), `uv.exe`, ONNX Runtime, DXC, and the VC++ runtime. `share\raea` holds the SDK, guides, skills and tools (3,652 files).

### Learning the commands

**Sources I read:**
- `.claude/skills/raea/SKILL.md`, `footage.md`, `3d.md`;
- `3d/scene.md`, `3d/materials.md`, `3d/meshes.md`, `3d/lights.md`;
- `motion/brand.md`, `motion/delivery.md`;
- `reference/cli.md` and `reference/sdk.md`.

The skill has **no matchmove guide**. I learnt `<Matchmove>` from the shipped source `share\raea\sdk\render\src\matchmove.tsx` and `share\raea\tools\matchmove\run.py`.

**Undocumented facts I had to dig out:**
- **`manifold.cylinder`:** the skill gives no signature. In `sdk/render/src/solid.ts` it is `(r, h)`, along z and centred. My first guess, `(h, r1, r2, segments)`, drew a wrong shape **with no error**.
- **3D type fonts:** `Text3D` has only bundled faces. `font="Bebas Neue"` **silently fell back** to Inter. The nearest bundled condensed face is **League Gothic**, and it works. The list is in `share\raea\skills\video-decompiler\TRAPS.md`: Inter, Roboto, Montserrat, Archivo Black, Oswald, League Gothic.
- **Bebas in 3D:** Bebas *can* appear in 3D through `<Screen crt={false} background="transparent">`. That component is an HTML page (with `@font-face`) drawn on a quad in the scene. I used it for (b) and (d).

### Commands (all from `...\raea\work\`)

```powershell
raea render text-arabic.tsx --at 10,60 -o out/c-stills2                         # stills
raea render text-arabic.tsx --alpha -o out/c-text-arabic.mov                      # alpha
raea render medal.tsx --at 15,45,80 -o out/a-stills2
raea render medal.tsx --alpha -o out/a-medal-v2.mov ; raea render medal.tsx -o out/a-medal-v2.mp4
raea render card.tsx --composition card --at 8,30,85 -o out/b-stills
raea render card.tsx --composition card --alpha -o out/b-card.mov
raea track media/lobby.mp4 -o out/lobby.solve.json                               # + --subject, --fov variants
raea track media/aisle.mp4 -o out/aisle.solve.json
raea render track-lobby.tsx -o out/d-lobby-stock.mp4
raea render track-aisle.tsx --composition aisle-sfm -o out/d-aisle-sfm.mp4
```

### (c) Arabic in Cairo 900 + Bebas English: works

- **File:** `work\text-arabic.tsx`. It's a 2D page.
- **Fonts:** declared with `@font-face`:
  - `media/fonts/Cairo-Black.ttf`, a static wght=900 instance I cut from Google's OFL variable Cairo with fontTools;
  - the variable `Cairo-Variable.ttf` at `fontWeight: 900`;
  - TOB's `BebasNeue.ttf`.
- **Still I looked at:** `out/c-stills2/frame-00001.png`, plus a composite over grey, `out/c-over-grey.png`.
  - **Shaping:** "أقوى نسخة منك" is fully joined and right-aligned.
  - **Mixed line:** "مستوى SPARTANS في ٣ أيام" keeps the Latin run left-to-right inside an RTL line.
  - **Wrapping:** words wrap right to left (the wrap overlapping the next block was my layout, not raea).
  - **Fonts:** both the static and the variable Cairo render at 900. Bebas is correct.
- **Alpha:** `out/c-text-arabic.mov`. qtrle `argb`, 90 frames, 2.1 MB. The composite over grey (`out/c-over-grey.png`) is clean.

### (a) 3D metallic `#1` medal rotating in: works

- **File:** `work\medal.tsx`.
- **Build:**
  - **Disc:** a Manifold disc with a recessed face, `metallic 1`, onyx.
  - **Rim:** a raised Triple-Red ring, `metallic 0.85`, with clearcoat.
  - **Ribbons:** red and onyx.
  - **Number:** `Text3D` "#1" in League Gothic, chrome.
  - **Lighting:** a Poly Haven CC0 studio HDRI (`studio_small_08_1k.hdr`, downloaded fine from `dl.polyhaven.org`), a key light, and a passing point-light glint.
  - **Motion:** 1.5 turns about Y with an ease-out cubic (no overshoot), rising and scaling, then a slow sway.
  - **Tone mapping:** `<ToneMapping mode="none" />` keeps Triple Red close to `#E10600`. AgX washed it to pink.
- **Stills I looked at:**
  - `out/a-sheet2.png` (frames 15/45/80);
  - `out/a-v2-sheet.png`: the MP4 next to the alpha composited over blue at frame 60. The metal reads as metal, and the alpha edge is clean.
- **Outputs:**
  - `out/a-medal-v2.mov`: alpha, qtrle, **187 MB for 3 s**;
  - `out/a-medal-v2.mp4`;
  - converted with the system ffmpeg: `out/a-medal-v2-prores4444.mov` (66 MB, 3 s to convert) and `out/a-medal-v2.webm` (VP9 alpha, 1 MB).
- **Checks to silence:** raea's checks *fail the render* on things a designer does on purpose:
  - **`clips`:** the number sits inside the disc. Answer: `allowOverlap`.
  - **`type-angle`:** "words seen from behind" while it spins. Answer: `read={false}` on the Text3D.
  - **`air`:** parts floating. This one is only a warning.
  - **`exposure`:** many frames "clip to white" on the alpha render, though the composite doesn't look clipped.

### (b) Frosted-glass/onyx card, Bebas "SPARTANS" + counter: works as translucent onyx, not true frosted glass

- **File:** `work\card.tsx`.
- **Build:**
  - **Slab:** a square-cornered Manifold slab (`roundedBox` r = 0.015) in onyx at alpha 0.82 (`alpha_mode="Blend"`), with clearcoat.
  - **Edge:** an unlit Triple-Red top strip.
  - **Face:** a `<Screen>` page with a "LEVEL 2" tag, Bebas "SPARTANS" and a counter from 0 to 111, ease-out, tabular numbers.
  - **Motion:** it swings from edge-on to the front in 20 frames, then drifts.
- **Stills:** `out/b-sheet2.png` shows frames 8/30/85 ("0", "97", "111").
- **Alpha:** `out/b-card.mov` (qtrle, 40 MB). Composited over the gym footage in `out/b-card-over-footage.mp4` and `out/b-comp-sheet.png`. It reads as a dark tinted glass card over the footage, and the Bebas type is crisp.
- **Real frosted glass (blurring what's behind it) is not achieved:**
  - With `specular_transmission: 1, perceptual_roughness: 0.45`, the card did not show a textured backdrop in the 3D. The backdrop was tried as an `ImagePlane` and as an unlit textured `Cuboid`. The card came out flat grey or black (`out/b-bg3-crop.png`).
  - A texture on the `Cuboid` also came out **upside down**.
  - Since raea's alpha output is composited over the footage *afterwards*, blurring the footage behind the card would have to be done in the compositor: a masked box-blur of the footage under the card's alpha. That is how HyperFrames' `backdrop-filter` would do it.

### (d) Matchmove: tried hard, does not hold on these clips

**Clips** (trimmed copies kept in `work\media\`, internal only):
- `hvCgDYFIRGY` (card #10) lobby gimbal push-in, 5.3–8.3 s and 5.2–11.8 s;
- `XUhA--3Iz2c` (card #2) aisle follow-cam, 21.0–23.3 s. This clip turned out to hide a jump cut at frame 23, so I also used a cut-free 21.8–23.3 s.

**What happened:**

1. **First `raea track` run:** it built its own Python env automatically with `uv` in `~\.cache\raea-matchmove` (311 MB, pycolmap 4.2.1, 87 s). Nothing was blocked.
2. **`--subject X,Y,W,H` fails on Windows:**
   - **Error:** `matchmove: tracking the subject: raea-perceive: usage: raea-perceive ingest CLIP ... | camera | performance ...`.
   - **Cause:** the Windows `raea-perceive.exe` has no `track` (EdgeTAM) command.
   - **Consequences:** moving people can't be masked out of the solve, and the "person walks in front of the 3D text" cut-out is unavailable.
3. **Without a subject, every clip fell back to a rotation-only solve:**

   | Clip | COLMAP result |
   |---|---|
   | lobby 3 s | registered 2/90 frames, `k1 59` |
   | lobby 6.6 s | 2/198, `k1 113` |
   | aisle | 2/69, `k1 43` |
   | aisle, cut-free | 2/45, `k1 73` |

   - **raea's message:** "falling back to a rotation-only solve; vertical field of view assumed: 40.0 degrees". Absurd `k1` values like these mean the first image pair diverged.
4. **The cause is partly raea's COLMAP settings:**
   - **Diagnosis:** `work\colmap_diag.py` repeats raea's steps in raea's own env. With `multiple_models = True`, COLMAP found a model that registered **69/69 frames** of the aisle clip (f = 631 px at half size, so about **74° vertical FOV**, error 1.07 px). raea runs with `multiple_models = False`.
   - **Patched copies:** `work\run_mm_patched.py`, and `run_mm_patched2.py`, which also sets `ba_refine_extra_params = False`. Both were run from the spike folder; raea's install was not edited.
   - **Results:** they got 11/69 and then a 42/69 SfM solve (2.1 px, FOV 73°, 27 frames interpolated). That clip contained the hidden cut, though. On the cut-free aisle clip I got 12/45, and on the lobby 3/90: rotation-only again.
   - **Conclusion:** COLMAP on these clips is fragile and partly non-deterministic.
5. **Rendering on the stock rotation-only solve:**
   - **Setup:** `<Matchmove src solve>` with a `<Screen>` TOB callout ("RECOVERY ZONE / LEVEL 1 · WARRIORS") on the lobby's back wall. A red 2D pin shows the same world point through `useMatchmove().project()`. The solve used `--fov 74`.
   - **Plate requirement:** the plate refused the trimmed MP4 at first with `has B-frames ...; use an edit mezzanine`. Re-encoding with `-bf 0` fixed it.
   - **Result (`out/d-lobby-zoom.png`, frames 15/50/89):** the camera pushes in, so the wall and chairs grow and move down, but the callout and pin stay roughly where they were on screen. The pin starts on the chair back and ends ~100 px above it.
   - **Verdict:** **it slides.** A rotation-only solve can't follow a push-in or a walk.
6. **Aisle with the 42-frame SfM solve (`out/d-aisle-strip.png`):** the floor callout jumps at the hidden cut and floats. This isn't a fair test, because the clip has a cut.

**Manual work to even attempt this:**
- trim each shot so it has no hidden cuts;
- re-encode without B-frames;
- guess the FOV;
- place callouts by trial in solve-world metres (a still per try);
- without subject masking, accept that callouts draw *over* people;
- patch raea's Python solver to get past the 2-frame failure.

Even then it held on none of the shots. A tripod or locked shot would be fine (raea's `static` mode), but that doesn't need matchmove.

---

## 2. Verdict per Jeff element type

| Jeff element | Test | Verdict | Evidence |
|---|---|---|---|
| Glossy 3D medal/badge rotating in (card #21) | (a) | **Can do** | `out/a-v2-sheet.png`, `a-medal-v2.mov`. Metal, clearcoat, HDRI reflections, clean alpha. Bebas isn't available for *extruded* 3D letters (League Gothic stands in). |
| 3D frosted price/stat card with a counter (card #7) | (b) | **Can do with work** | `out/b-comp-sheet.png`. The 3D swing, Bebas face (via `<Screen>`) and counter are good. True frosted blur of the footage behind isn't achieved in raea. Do it in the compositor. |
| Arabic + English titles | (c) | **Can do** | `out/c-stills2/frame-00001.png`. Correct shaping, RTL and bidi; Cairo 900 static and variable both work. |
| Camera-tracked callouts on walls and floors in gimbal/handheld shots (cards #10, #2) | (d) | **Can't (on this laptop, these clips)** | `out/d-lobby-zoom.png`, `out/d-aisle-strip.png`. The solve falls back to rotation-only and the callout slides about 100 px. Subject masking and the cut-out are missing on Windows. |
| 3D type extruded in a brand face | (a) | Can't with Bebas | `Text3D` uses bundled faces only; it fell back silently. |

## 3. Integration

**How the output joins a reel:**
- **Alpha:** `--alpha` writes QuickTime Animation (qtrle, `argb`) on Windows; ProRes is Mac-only. The files are big: 187 MB for the 3 s medal, 40 MB for the card, 2 MB for flat text. Convert with the *system* ffmpeg:
  - ProRes 4444: `-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le` (66 MB, 3 s);
  - VP9 WebM alpha: `-c:v libvpx-vp9 -pix_fmt yuva420p` (1 MB).

  `ffmpeg overlay=format=auto` over the footage worked (`out/b-card-over-footage.mp4`).
- **PNG frames:** `--alpha -o DIR/` gives a transparent PNG sequence.
- **Opaque MP4 on Windows:** H.264 Constrained Baseline (openh264) with **Opus** audio (per the skill). Use `raea media share` or re-encode for delivery.
- **`raea export layers` / `xml` / `capcut`:** they exist, but I didn't test them.

**Render speed at 1080×1920 / 30 fps on the RTX 2000 Ada:**
- **Process startup:** every `raea render` call pays about 12–15 s of JS/engine startup before frame 0. A single still takes 14–24 s wall.

| Test (90 frames unless noted) | Engine time | Wall time |
|---|---|---|
| (c) text, alpha | "90 frames in 2.03 s" | 20 s |
| (a) medal, MP4 | 144 ms/frame | 62 s |
| (a) medal, alpha | — | 58 s |
| (b) card, alpha | — | 35 s |
| (d) matchmove plate + Screen, MP4 | 80–92 ms/frame | 45–49 s |
| `raea track` (CPU COLMAP) | — | 22–85 s per 1.5–6.6 s clip (+87 s one-time env setup) |

**Fonts:**
- **2D page:** Bebas Neue, Cairo (static and variable) and Inter all work through `@font-face` with files in `media/fonts/`.
- **3D world:** `Text3D` and `RichText` only draw bundled faces. Bebas falls back to Inter without a warning. Use `<Screen>` for brand type in 3D.

**GPU, Vulkan and DX12:**
- **Requirement:** the README says "Windows 10 or 11, a DirectX 12 or Vulkan GPU driver; with no GPU, Mesa's lavapipe and `WGPU_BACKEND=vulkan`".
- **Tested:** both `WGPU_BACKEND=dx12` and `WGPU_BACKEND=vulkan` rendered the medal still (18 s / 21 s) on NVIDIA driver 596.71.
- **Default:** with nothing set, it ran on the GPU ("pages handed to raea-render on the GPU"). The log doesn't name the backend.

## 4. Install footprint and licence

**Footprint:**

| Item | Size |
|---|---|
| Zip download | 361 MB |
| Extracted (`%LOCALAPPDATA%\raea`) | 955 MB |
| Matchmove env (`%USERPROFILE%\.cache\raea-matchmove`, made on the first `raea track`) | 311 MB |
| `%USERPROFILE%\.raea` | created, near-empty |

Optional extras I didn't install: `raea setup motion` is about 26 GB; Blender and Godot are downloaded on demand. The Windows zip contains no licence file for raea itself (only the bundled third-party licences in `bin\`). The licence text below is from the repository.

**Licence: FSL-1.1-ALv2.** Quoted from `https://raw.githubusercontent.com/shinyobjectz/raea/main/LICENSE`:

> we hereby grant you the right to use, copy, modify, create derivative works, publicly perform, publicly display and redistribute the Software for any Permitted Purpose identified below.
>
> A Permitted Purpose is any purpose other than a Competing Use. A Competing Use means making the Software available to others in a commercial product or service that: 1. substitutes for the Software; 2. substitutes for any other product or service we offer using the Software that exists as of the date we make the Software available; or 3. offers the same or substantially similar functionality as the Software.
>
> Permitted Purposes specifically include using the Software: 1. for your internal use and access; ... 4. in connection with professional services that you provide to a licensee using the Software in accordance with these Terms and Conditions.
>
> We hereby irrevocably grant you an additional license to use the Software under the Apache License, Version 2.0 that is effective on the second anniversary of the date we make the Software available.

**What it means for TOB:**
- **Allowed:** a small Egyptian gym running raea on its own laptop to make its own reels is internal use, not a Competing Use. The licence puts no restriction on the videos raea produces, and charges no fee.
- **Not allowed:** offering raea, or a raea-powered render or editing service, to others.
- **Bundled parts:** they carry their own licences (FFmpeg LGPL, ONNX Runtime MIT, DXC, uv Apache/MIT).
- **Optional extras:** each brings its own licence terms (Kimodo/Llama 3 for `make motion`, Poly Haven CC0 HDRIs).
- **Network use:** `raea bug`, `raea ask` and `raea gen` send data to raea's servers or paid APIs. None of my renders needed an account.

## 5. Problems and caveats

- **Known bug (PLAYBOOK §4.6) reproduced** on every full-length render:
  - **Symptom:** after `APPLIED 90 frames ...` and `raea render: 0 errors`, it prints `Error: file://...\sdk\goal\src\run.ts: Error: Could not find export 'spawn' in module 'raea:node/child_process'` and `fix every ERROR above, then render again`, then **exits 1**.
  - **Effect:** the output file is complete and correct.
  - **What to do:** judge by the `APPLIED` line and the frames.
  - **Not affected:** still renders (`--at`, `--frame`) didn't print the `spawn` error. Their PowerShell exit code still varied (0 or 1) with warnings on stderr, as README says to expect.
- **Checks that fail renders on purpose-made design:**
  - **`clips` (overlap) and `type-angle` (3D words seen from behind while spinning):** each fails the render (exit 1). Silence them with `allowOverlap` and `read={false}`.
  - **`air` and `exposure`:** warnings that appear on most 3D shots.
  - **Exposure on alpha renders:** the check seems to read transparent pixels as clipped white.
- **Silent fallbacks:**
  - a wrong `manifold.cylinder` signature drew garbage without an error;
  - an unknown `Text3D` font fell back to Inter.
- **Windows gaps:**
  - no `raea-perceive track`, so no matchmove subject mask or cut-out;
  - alpha is qtrle (huge files), not ProRes;
  - raea's bundled ffmpeg shadows the system ffmpeg when raea's `bin` is first on PATH.
- **Matchmove plate:** it rejects inputs with B-frames ("use an edit mezzanine"). Re-encode with `-bf 0`, or use `raea mezz`.
- **Network:** `curl.exe` downloads from GitHub fail on this network (revocation check). `Invoke-WebRequest` works. Poly Haven and Google Fonts raw downloads worked.
- **Version:** the repo pins `0.1.17-rc4`. `0.1.17` and `0.2.0` are out (13 Dec 2026) with Windows zips. The `spawn` bug and the matchmove issues may be fixed there; this spike didn't test them.
