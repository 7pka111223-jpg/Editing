# TripleOneBars reels in the Jeff Nippard style: design

**Date:** 2026-12-21.
**Status:** draft for approval.
**Evidence base:** [`docs/research/shorts-fitness-sports/jeff-nippard-editing-report.md`](../../research/shorts-fitness-sports/jeff-nippard-editing-report.md) (21 Jeff Nippard Shorts, reverse-engineered).
**Brand:** [`design/tripleonebars/README.md`](../../../design/tripleonebars/README.md).
**Delivery spec:** PLAYBOOK §0.

## Intent

TripleOneBars (TOB) coaches explain calisthenics on camera: athletes, levels, movements, the science. The reels
should hold attention the way Jeff Nippard's Shorts do:
- **Proof on screen** for every claim.
- **Muscles lit up** as they're named.
- **Calm captions** and **graphics that sit in the room**.

Everything stays in TOB's look. An AI agent in this repo does the editing from the coaches' footage, so the kit
must be a set of agent instructions plus the code they call.

**Success** means the agent can take a raw take from the CFC branch and deliver a 1080×1920 reel that:
- passes PLAYBOOK §0;
- uses only TOB colours and fonts;
- has a hook at frame 0, phrase captions in Egyptian Arabic or a mix, highlighted muscles, rotoscoped depth
  where it helps, SFX on graphic events and a music bed;
- comes from a storyboard the user approved first.

## Decided by the user
- **On camera:** TOB calisthenics coaches, mainly Bebo, Sameh, Farah, Rowaida and Donia; sometimes athletes.
- **Language:** Egyptian Arabic, sometimes mixed with English.
- **Location:** mostly the CFC branch gym, sometimes New Cairo.
- **Gear:** iPhone 17, DJI gimbal, DJI Mic Mini 2; DJI Osmo Nano rarely.
- **Formats:**
  - technique breakdowns;
  - myth-busting;
  - quizzes;
  - transformations;
  - class announcements;
  - athlete interviews;
  - scientific facts about calisthenics;
  - breakdowns of TOB's levels;
  - Ladies Only promotions;
  - lead generation.
- **Muscle highlighting:**
  - when the coach **demonstrates** the move, the muscle lights up **on the coach's own body** and follows it;
  - otherwise a **separate anatomy figure** appears beside them with the muscle highlighted;
  - **exception:** reels with the female coaches (Farah, Rowaida, Donia) and all **Ladies Only** reels always use
    the separate anatomy figure, never on-body highlights.
- **TOB levels:** 3, always in English: **Warriors**, **Spartans**, **Legends**. The level ladder is built for
  these three.
- **CTAs:** point to **Instagram DM**. The keyword is set per reel; the Ladies Only reel used "LADIES".
- **Handle:** **@tripleonebars** (confirmed) on CTA and end cards.
- **Intake:** the skill must **always ask the user** for the data and files it needs before editing:
  - footage and transcript;
  - format and coach;
  - claims and sources;
  - offer details and DM keyword;
  - music.

  It never fills gaps with guesses.
- **Glow:** **allowed when needed**: muscle highlights, outlines, hero numbers. This overrides the TOB README's
  ban for this kit. Colours stay TOB.
- **Arabic transcripts:** **the user provides the transcript** (SRT or text, ideally with timings). Whisper
  large-v3 on the laptop runs **only when the user asks for it**.
- **Tools:** investigate and use the repo's installed tools and skills (HyperFrames, Remotion, Tesseract 3D, raea,
  animate, …) to replicate Jeff's motion graphics, including 3D, in TOB style.
- **Test footage:** no real CFC clip is available yet.
- **Scope:** the kit covers 8 areas: hooks (visual, text, sound), rotoscoping, captions, motion graphics,
  illustrations and muscle highlighting, SFX, background music, and storyboards.
- **Brand:** TripleOneBars colours and fonts only.

## Goals
- One **house skill**, `tob-reels`, that an agent follows end to end, from brief through storyboard, shooting
  notes, edit, render and QA, and that routes each step to the right tool.
- A **reference** per area (the 8 above, plus shooting and QA), each translating the Jeff technique into TOB terms
  with exact commands.
- **Reusable code:**
  - an HTML/JS component library for the graphics;
  - a frame-exact renderer;
  - a caption builder for Arabic and mixed text;
  - a muscle tracker for on-body highlights;
  - a TOB-styled anatomy figure;
  - an SFX kit;
  - a storyboard generator.
- **A format template** for each of the 10 formats: a beat sheet, the components used, and a hook pattern.
- **Integration:** PLAYBOOK, CLAUDE.md and the TOB README point to the skill, so any agent session finds it.

## Non-goals
- Copying Jeff's footage, graphics, illustrations, wording or identity. Only techniques transfer.
- Posting, scheduling or uploading anything.
- AI-generated video, avatars or voice clones.
- Long-form (16:9) editing. Reels only, though the components shouldn't block 4:5 later.

## Anti-goals (a failure even if it renders)
- **Off-brand:** any colour outside TOB tokens, gradients on UI chrome, bouncy or overshooting motion, rounded
  "template" pills, word-by-word karaoke pops, emoji. (Glows are allowed in TOB colours when needed.)
- **Wrong muscle:** a highlight on the wrong muscle, or one that slides off the body. For a coaching brand this
  costs more credibility than having no highlight.
- **Broken Arabic:** disconnected letters, wrong direction, English loanwords in the wrong order.
- **Caption collisions:** captions under the app's buttons, or covering a face or a graphic.
- **Unchecked science:** a "scientific fact" on screen without a cited, checked source.
- **Mismatched delivery:** 24 fps, wrong loudness, or a 16:9 crop of a face.

## Constraints
- **Environments:** the Windows laptop (RTX 2000 Ada 8 GB; Hugging Face blocked; corporate TLS) and the cloud
  container (CPU only). Everything in this kit must run on the laptop. Hugging Face-only models are out.
- **Repo rules:**
  - Media stays out of git.
  - Vendored skills aren't edited by hand; a house skill (like `pixel-style`) is.
  - Source media is never overwritten.
- **Verified laptop building blocks (2026-12-20/21):**
  - `scripts/roto.py` (SAM 2.1, CUDA) and `scripts/matte.py` (RVM);
  - the tint and outline recipes in PLAYBOOK §4.7e;
  - ffmpeg drawtext with the `.ttf` brand fonts;
  - Node 24 and installed Chrome;
  - downloads that work from the laptop:
    - Playwright Chromium (178 MB);
    - MediaPipe on PyPI, plus its pose model from Google storage (9.4 MB);
    - Openverse search;
    - GitHub raw files.
- **Licences:**
  - The anatomy figure comes from `react-body-highlighter` (MIT, GitHub).
  - SFX are CC0 or CC-BY from Openverse, verified per ID and credited.
  - Fonts are OFL (Cairo 900 has to be added alongside the bundled ones).
  - **TOB's licence position** (user, 2026-12-21): revenue under US$5,000 a year; 3 co-owners; the coaches are
    freelance, not employees.
    - **Tesseract:** usable. Its separate-agreement clause applies only to "Covered Businesses" with revenue of
      US$1M or more.
    - **Remotion:** usable. Its licence covers "a for-profit organization with up to 3 employees" (newer wording:
      "headcount of up to 3 people"), and TOB is at that limit. The skill flags that a fourth employee would need
      a Remotion company licence. This is a reading of the licence texts, not legal advice.

## How it works

### Engine: HTML compositions rendered frame-exactly
- **Composition:** each reel is a single HTML page made of TOB components, driven by one `reel.json`
  (timeline, captions, graphics, muscles, SFX cues).
- **Rendering:** `render.mjs` (Playwright, adapted from `projects/ladies-only/motion/render_hq.js`) seeks every
  frame and pipes PNGs to ffmpeg. It outputs either the finished reel over the footage or a transparent
  ProRes 4444 overlay.
- **Why this engine:** it is proven on the Ladies Only reel, including Arabic shaping in Chromium. It gives full
  control of TOB motion and has no account or cloud dependency.
- **HyperFrames:** stays available for one-off pieces, but the kit doesn't depend on it.

### The 8 areas

**1. Hooks.** A hook library per format, built on what Jeff does:
- frame 0 is the hook, with the caption already on screen and the action already under way;
- sound on frame 0;
- the first cut is late, about 2–3 s.

Each pattern is written as visual + text + sound: the pyramid build, the clone, the lineup, the blurred level
ladder with a "?", the myth statement plus a red X, the before/after flash.

**2. Rotoscoping.**
- **Tools:** `matte.py` when the coach is alone in frame; `roto.py` when one person among several (a quiz
  athlete).
- **Recipes:**
  - the depth sandwich: a graphic behind the coach;
  - quiz flashes: a TOB-colour tint on one person;
  - outlines in chalk or red, with no glow;
  - a presenter cut-out over an onyx canvas;
  - clone splits from a locked phone.
- **Shooting rule:** keep the phone locked during cut-out beats, and record 3 s of empty background.

**3. Captions.**
- **Style:** phrase by phrase, 2–5 words, one line; white with an onyx stroke and shadow, as Jeff does.
- **Fonts:** Arabic in **Cairo 900**, English words in **Bebas Neue** (uppercase), digits as numerals.
- **Placement:** per shot into empty space, never in the §0 keep-out zones, never over a face or graphic.
  Captions hide while a graphic is talking.
- **Source:**
  - **The user provides the Arabic or mixed transcript.** `captions.py` aligns it to the audio and groups it into
    phrases. With an SRT, its timings are used; with plain text, the agent asks for timings or for permission to
    run Whisper.
  - **Whisper large-v3** runs on the laptop GPU **only when the user asks for it**. The `openai-whisper` package
    downloads from `openaipublic.azureedge.net` (verified reachable, 3.1 GB). Benchmark: WER 39 % vs Deepgram's
    33 % on Egyptian TV speech, PLAYBOOK §4.12.
  - Deepgram nova-3 `ar-EG` is used only in the cloud session, and only when asked (unreachable from the laptop,
    HTTP 503).
  - The coach or user proofreads Arabic captions in the storyboard.
- **Emphasis:** at most one red keyword block per caption (the TOB "one red thing" rule).

**4. Motion graphics.** A TOB component library. Each component is square-cornered, in onyx, chalk and red,
using the calm enter/exit motion.

| Component | Use |
|---|---|
| Level ladder | TOB levels; the equivalent of Jeff's tier list |
| Quiz card and result | Quizzes |
| Evidence card | Study, number or quote, with source line |
| Counter and before/after split | Reps, hold time, kg, months |
| Name / credential card | Coaches and athletes |
| Offer / CTA card | Classes, Ladies Only, leads |
| Persistent HUD | Timer, rep counter |
| Section banner | — |
| Freeze-frame callout with alignment line | Technique cues |
| Picture-in-picture bubble (square, not round) | — |
| Digital punch-in camera | On a single locked take |

**5. Illustrations and muscle highlighting.**
- **On the body (demonstrations):** `muscles_track.py` runs MediaPipe pose per frame and builds each named
  muscle region (lats, pecs, front/side/rear delts, biceps, triceps, forearms, abs, obliques, glutes, quads,
  hamstrings, calves, traps) from the body landmarks. It then clips the region to the coach's matte, and the
  renderer fills it Triple Red in multiply at a set opacity, with a soft edge and no glow.
- **The anatomy figure (talking):** `react-body-highlighter`'s front and back muscle shapes, restyled:
  - body in graphite with a chalk outline;
  - target muscle in Triple Red;
  - assisting muscles in chalk at reduced opacity.

  It appears as a component beside the coach.
- **Wrong muscle guard:** muscle names come from a fixed list with Arabic and English labels. The agent shows a
  still of the highlighted frame in the storyboard for the user to approve.

**6. SFX.**
- **Kit:** a TOB SFX kit of about 20 CC0/CC-BY sounds by role:
  - pop (card in), tick (counter), ding (level or answer in), buzz (wrong), whoosh (whip);
  - riser (before a reveal), impact (hook), click (UI), shutter (freeze).
- **Fetch:** `sfx_kit.py` fetches them from Openverse, verifies each licence by ID, stores them outside git, and
  writes `CREDITS.md`.
- **Mix:** one sound per graphic event, aligned on its transient, about 10 per reel (Jeff's median).

**7. Background music.**
- **Bed:** a low bed about 18–20 dB under the voice, ducked, with cuts following sentences rather than the beat
  (as Jeff does).
- **Sources:**
  - **On the laptop:** the user's licensed tracks, or no bed, leaving space for a trending sound added in the
    Instagram or TikTok app.
  - **In the cloud session only:** an ACE-Step bed (its weights are on Hugging Face, blocked on the laptop).
- **Masters:** always deliver two, with music and voice+SFX only.

**8. Storyboard.** Two modes:
- **Before the shoot:** a shot list per format for CFC. It covers:
  - phone placement: locked or gimbal;
  - where the coach stands, leaving room for graphics;
  - clean plates;
  - lines to say;
  - extra angles.
- **Before the edit:** an HTML board with one still per beat: time, caption, graphic, muscle, SFX and the hook
  frame.

  It is built by `storyboard.py` from the format template and the transcript, and approved before rendering, as
  in `projects/ladies-only/motion/storyboard/`.

### Shooting guide for this kit
- **iPhone 17:** 4K, 30 fps (never 24 for reels), HDR video off (avoids washed-out exports), auto exposure
  and focus locked, 1× lens.
- **Gimbal:** locked/tripod mode for cut-out and clone beats; follow mode only for movement b-roll.
- **Audio:** DJI Mic Mini 2 on the coach, plus safety track. The Osmo Nano as a second angle: clap to sync.
- **Framing:** the coach off-centre, leaving the other third for graphics; head and feet clear of the §0 zones.

### Files

| Where | What |
|---|---|
| `.claude/skills/tob-reels/SKILL.md` | Workflow and router (house skill, edited by hand) |
| `.claude/skills/tob-reels/references/` | `hooks.md`, `formats.md` (10 templates), `captions.md`, `rotoscoping.md`, `motion-graphics.md`, `muscles.md`, `sfx.md`, `music.md`, `storyboard.md`, `shooting.md`, `qa.md` |
| `.claude/skills/tob-reels/engine/` | `t1.css` (from tokens), `components/*.js`, `reel.html`, `render.mjs`, `build.py` |
| `.claude/skills/tob-reels/scripts/` | `captions.py`, `muscles_track.py`, `track_plane.py`, `sfx_kit.py`, `storyboard.py`, `qa.py` |
| `.claude/skills/tob-reels/assets/` | `anatomy/front.svg`, `anatomy/back.svg` (restyled, MIT notice), `muscles.json` (names in Arabic and English) |
| `design/tripleonebars/fonts/` | Add Cairo 900 (OFL) |
| `PLAYBOOK.md`, `CLAUDE.md`, `README.md`, `design/tripleonebars/README.md` | New pipeline §3.F and card §4.21; routing lines updated to make `tob-reels` the TOB default; `scripts/install-ml.sh` gains the MediaPipe and openai-whisper installs |

## Calls I made (the user can override)
1. **Quiz feedback:**
   - wrong answer = Triple Red full-body tint;
   - right answer = chalk outline plus a ✓.

   This replaces Jeff's green, since there's no green in TOB. The catalogue's line for this element in
   `jeff-mg-catalogue.md` proposes the reverse; this design governs.
2. **Glow** is used where it helps: muscle highlights, outlines, hero numbers. It is in TOB colours only (red
   glow on onyx, chalk glow), never rainbow or neon colours (user decision).
3. **Assisting muscles** are shown in chalk at reduced opacity; only the target muscle is red.
4. **The engine** is a house Playwright renderer for compositing, captions and 2D components; 3D and tracked
   effects follow the tool investigation (call 15).
5. **One optional red keyword block** per caption is allowed, otherwise none.
6. **Two masters:** with music, and without.
7. **Transcripts come from the user.** Whisper runs only when the user asks for it (user decision, replacing
   my earlier call).
8. **Asset storage:**
   - SFX audio lives outside git, fetched and licence-checked by script; only the manifest and credits are
     committed.
   - The anatomy SVGs are committed: a restyled, hand-split derivative of `react-body-highlighter` (MIT notice
     kept). Its source has no separate lats or side delts, so those shapes are drawn as part of the restyle.
9. **Intake first:** the skill opens with an intake checklist per format: footage, transcript, coach, claims and
   sources, offer, DM keyword, music. Missing items are asked for before any work. Then it generates the shoot
   list (when footage isn't filmed yet), then the edit storyboard, and renders only after approval.
10. **`tob-reels` is the default** for TOB reels in this repo. `t1motion` (an account skill, not in this repo) is
    used only when the user names it. PLAYBOOK §3.A and the TOB README's routing lines are rewritten to say so.
    The Jeff-style static red keyword replaces the gliding red word block for this kit.
11. **On-body fallback:** `muscles_track.py` scores pose confidence per frame. When it's low (handstands, levers,
    back-to-camera), the reel uses the anatomy figure for that beat instead, and the storyboard says so. The
    user approves on-body highlights from storyboard stills.
12. **Science checks:** for scientific-fact and myth-busting reels, the agent finds the claim in a primary source
    (PubMed or the journal), cites it on the evidence card (author, year, journal), and lists it in the
    storyboard for the coach to confirm. Nothing unsourced goes on screen.
13. **TOB facts come from the user per reel:** class details, prices, DM keyword, credentials. The kit asks; it
    never invents them. The level ladder is fixed to Warriors, Spartans and Legends (it can take 3–8 rows if
    levels change). The Instagram handle shown on CTA and end cards is @tripleonebars (confirmed).
14. **Testing without a CFC clip:**
    - The engine, captions, components, anatomy figure, SFX kit and storyboard get tested on synthetic and
      stand-in footage.
    - On-body muscle tracking gets tested on stand-in footage of a person exercising, kept outside git.
    - The kit is labelled "unproven on real TOB footage" until the first CFC clip runs end to end; the first
      real reel is the acceptance test.
15. **Tools, decided by the investigation** (2026-12-21; reports in [`docs/research/mg-tools/`](../../research/mg-tools/),
    renders checked by eye):

    | Job | Tool | Evidence |
    |---|---|---|
    | Compositing, captions, 2D components, level ladder, anatomy figure | House Playwright renderer (from `render_hq.js`) | `html-engines.md`: 2–4× faster than HyperFrames; Arabic RTL correct; ProRes 4444 and VP9 alpha; motion blur |
    | 3D cards, counters, badges | three.js inside the same pages (WebGL runs on the GPU in headless Chrome) | `html-engines.md`: onyx glass card counting to 2,450 |
    | Premium 3D (path-traced glass or metal, medal) | Tesseract `tsrct` 0.10.0, optional | `tesseract.md`: installed user-level; ladder, card and Arabic all work. Its own person matte and denoiser are blocked by the network, so rembg or `matte.py` mattes are loaded as track mattes. Path-traced glass takes ~3 s per frame |
    | Graphics pinned to walls, floors, benches in moving shots | New `track_plane.py`: OpenCV point tracking plus a homography, with a re-alignment pass | `tracking.md`: ≤1 px drift on 6 test shots; labels hide on frames it can't trust |
    | On-body muscle highlight (male coaches, upright moves) | New `muscles_track.py`: MediaPipe pose, two-way smoothing, a bone-length and left/right-flip guard, clipped to a `matte.py` matte | `tracking.md`: front and ¾ upright shots work; back views and inverted moves fail, and MediaPipe's own confidence can't detect it. The guard catches them, and those beats fall back to the figure |
    | Person and object cut-outs | `matte.py` (RVM), `roto.py` (SAM 2.1); rembg for Tesseract mattes | PLAYBOOK §4.7 |
    | Safe-zone QA | `npx hyperframes check`, optional, alongside the kit's own `qa.py` | `html-engines.md` |
    | **Not used** | raea | `raea.md`: 3D works, but matchmove slid ~100 px and its alpha output needs conversion. It stays in the toolkit for other jobs |

    - **Anatomy data:** `react-body-highlighter` has no separate lats or side delts. They are drawn into the
      restyled SVG.
    - **Arabic in Python images:** Pillow on this machine can't join Arabic letters, so all text, including
      tracked labels, is rendered in Chromium and then warped.

## Left to the builder
- Component APIs and animation timings within the TOB motion rules.
- The muscle-region geometry per muscle, and opacity values.
- The exact phrase-grouping rules for Arabic.
- How the format templates are expressed (JSON or Markdown).
- The test plan. Real-footage acceptance waits for the first CFC clip (call 14).
