# TripleOneBars design system (motion graphics)

The default look for every motion graphic, title, caption, lower third, end card and on-screen text made in
this repo, whatever the tool. Use another look only when the user says the video is for a client or another
brand. It overrides each tool's own default style and any Video Manifest style.

Source: the "TripleOneBars Design System" section of the `t1motion` skill (synced account skill
`anthropic-skills:t1motion`). Machine-readable: [`tokens.json`](tokens.json); CSS: [`tokens.css`](tokens.css);
fonts: [`fonts/`](fonts/) (OFL 1.1, see `fonts/OFL.txt`; `.woff2` for browsers, `.ttf` copies converted with
fontTools for ffmpeg, raea and other native renderers).

> **One headline font everywhere.** Carousels use **Bebas Neue** too (decided 2026-12-06; the `t1carousel`
> skill used Anton before). Anton is no longer a brand font.

## Colour

| Token | Hex | Use |
|---|---|---|
| Triple Red | `#E10600` | The **only** accent, on one thing per frame. Pressed/hover `#B30500` |
| Onyx | `#0A0A0A` | Dark base |
| Steel / Graphite | `#1A1A1A` / `#262626` | Dark surfaces |
| White | `#FFFFFF` | Text on dark |
| Bone / Chalk | `#FAFAFA` / `#F4F4F4` | Light surfaces / light base |

- Signature pairing: onyx + white + red. Everyday: chalk + black + red.
- Red field with white text: **one hero moment per reel**, usually the offer.
- Never red body text on black. Error red `#DC2626` is not brand red.
- Over dark or night footage, put text on an onyx `rgba(10,10,10,.9)` or chalk panel.

## Type

| Role | Font | Rules |
|---|---|---|
| Display, big words, numbers, hero stats | **Bebas Neue** 400 | always uppercase, never italic |
| UI, sentences, labels | **Inter** | labels 700 uppercase, tracked 0.06em |
| Timers, reps, timecodes, HUDs, dates | **JetBrains Mono** 700 | tabular figures |
| Arabic captions and UI | **Cairo** 900 | not bundled; Google Fonts family "Cairo" |

Numerals as digits ("3 sets", "15%").

## Shape, icons, motion

- Corners 0–4px. No pills, no soft blobs; bars, tags and frames are rectangles (device mockups excepted).
- One icon set, one stroke weight (~3.2 for icons drawn at 150px+ over footage).
- Motion is decisive, never bouncy: damped springs (ζ ≥ 0.86), no overshoot.
- Default overlay on finished video: **enter** fade + rise 50→0px + blur 8→0 over 0.35 s; **exit** 0.3 s fade
  with a 20px lift. Scale slams (2.2→1) only when the user asks for a high-energy edit.

## Copy on screen

Direct, athletic, about five words per line. No exclamation points, no emoji, never punching down at
beginners. Never print a social handle the user hasn't confirmed; use the brand name.

## Banned

Bouncy easing, particles, glows (exception: the tob-reels kit allows glows in TOB colours only), gradients on UI chrome, rounded "template" looks, mixed icon strokes, dead
time, made-up data, other brands' names or logos on mockups, unconfirmed handles.

## Applying it per tool

| Tool | How |
|---|---|
| **t1motion** skill (if listed) | First choice for TripleOneBars talking-head reels: the look is built in. |
| **tob-reels** house skill (`.claude/skills/tob-reels`) | Default for TOB coach reels; loads `tokens.css`/`tokens.json` and the fonts here, Cairo 900 bundled for Arabic. Glow is allowed for this kit, in TOB colours only. |
| motion-graphics router | Treat this file as the creator's style (the "manifest"); apply it to whichever repo it picks. |
| HTML/CSS tools (HyperFrames local skills, Remotion, storyboard frames) | Link `tokens.css`; use `--t1-*` variables and the `.t1-*` classes. |
| HyperFrames registry / `media-use` caption presets | Off-brand as shipped: "Hype" (scale-pop, `back.out`), "Social" (bounce, `elastic.out`, coloured pills), `caption-neon-glow`, `-pill-karaoke`, `-emoji-pop`, `-gradient-fill`, `-particle-burst`, `-glitch-rgb`. Closest: `caption-highlight`, restyled with the tokens (square 0–4px block, red on the spoken word, Bebas/Cairo). HyperFrames' default overlay (glass card, 0.4 s `power2.out` fade) is replaced by the enter/exit above. |
| animate | Its single file allows system fonts only: install Bebas Neue, Inter and Cairo on the machine first. Use its `SPRING.smooth` or `SPRING.heavy` presets (damping ratio ≈ 1.0); `snappy` (≈ 0.84) and `playful` (≈ 0.43) overshoot. Its shipped styles (cut paper, riso…) keep their own palettes: use them only when the user asks for that style. |
| lemo-opuscar | Each style carries its own type and colour ("the caption design is part of the style"). TripleOneBars applies only if the user asks for a TOB version. |
| Tesseract | Import the fonts with `import-font`. Replace its caption default (dark rounded box at y 1550–1770, inside the bottom UI zone) with a square onyx panel in the PLAYBOOK §0 caption band. |
| raea `HugText` | Set the radius to 0–4px (its default is one rounded pill). Light only the keyword in red, not every spoken word. |
| **HyperFrames MCP** (`compose`) | No custom brand slot: pass `designSource: "tripleonebars"` and put the Colour, Type, Shape and Banned sections into the prompt. None of its presets match (blockframe is the closest but uses pink/yellow and Anton). |
| **ChatCut** | Saved Design Style **TripleOneBars** (`d01c0f76f0`). Select it per project with `manage_design_style action:"apply" designStyleId:"d01c0f76f0"`, then confirm with `get`. Font names are verified in its render catalogue. |
| **raea** (TSX) | Hard-code the hex values from `tokens.json`; load fonts from `fonts/` (untested: raea may want TTF/OTF). |
| OpenScreen annotations / effects | Red `#E10600` for the single highlight, onyx/chalk panels, Bebas Neue/Inter text, square corners. |
| ffmpeg `drawtext` (verified on Linux and Windows) | `fontfile=design/tripleonebars/fonts/BebasNeue.ttf:expansion=none`, `fontcolor=0xE10600` / `white`, `box=1:boxcolor=0x0A0A0AE6`. Use the **`.ttf`** copies: the Windows ffmpeg build (gyan 9.1) silently falls back to a serif font with the `.woff2` (verified 2026-12-20). `expansion=none` or a `%` in the text silently renders nothing. |

`sample.html` is a verified reference frame (all three fonts load in Chromium). Check a rendered still against this page (colours, uppercase display, corners, one red thing) before
rendering the full animation.
