# Pixel style: measurable parameters

**Sources.** "Said" = the tutorial's narration states it (timestamp). "Chosen" = a default picked for this
skill, because the video's frames could not be seen (see `source-breakdown.md`). Every value can be changed in
the spec: per element, or for the whole look with `"style": {...}` (keys of `VARIANTS` in `pixel_style.py`).
Pixel sizes are for a 1080-wide frame; the renderer scales them with the width.

## Frame and grade

| Parameter | Faithful | TripleOneBars | Source |
|---|---|---|---|
| Canvas | 1080×1920, 30 fps | same | said (05:28) |
| Contrast | ×1.12 (`eq=contrast`) | same | said "really contrasty" (00:32); value chosen |
| Saturation | ×1.28 | same | said "pushed" (00:36); value chosen |
| Brightness | −0.02 | same | chosen |
| Shadow crush | curves 0.06 → 0, 0.5 → 0.48, 0.88 → 0.92 | same | said "blacks are really black" (00:34); values chosen |

## Text

| Parameter | Faithful | TripleOneBars | Source |
|---|---|---|---|
| Font, line / keyword / sub | Inter Bold / Inter Black / Inter Medium | Bebas Neue / Bebas Neue / Inter Bold 0.06 em tracking, upper case | Inter said (01:24); weights chosen |
| Size, line / keyword / sub | 64 / 240 / 58 px | same | "giant" keyword said (01:38); values chosen |
| Layout | centred stack: line y 0.27, keyword 0.355, sub 0.44 (of height) | same | said: middle, keyword lowered (01:38–01:56) |
| Colour | white; keyword accent | white; keyword `#E10600` | red keyword said (08:52) |
| Accent | `#FF2D2D` | `#E10600` (Triple Red) | red said; hue chosen |
| Line entrance | per word, −40 px → 0, opacity 0 → 1, 0.35 s, 0.06 s stagger, cubic ease-out | per word, +50 px → 0, opacity, blur 8 → 0, 0.35 s | said (01:56–03:00); values chosen |
| Keyword entrance | scale 0 → 1.18 (at 42%) → 0.96 (70%) → 1.0, 0.45 s | scale 0.9 → 1.0 + fade, 0.35 s, no overshoot | overshoot said (03:08–04:20) |
| Keyword glow | two blurred copies (radius 5% and 16% of the glyph height), 0 → peak at the overshoot (0.19 s) → 0 about 0.55 s later | none | Deep Glow said (09:07) |
| Sub entrance | per word from −80 px, blur 10 → 0, opacity | same as line | said (04:21–04:45) |
| Exit (`out`) | 0.3 s fade + 20 px lift | same | chosen (TripleOneBars exit) |

## Video cards

| Parameter | Faithful | TripleOneBars | Source |
|---|---|---|---|
| Count / layout | 3, x 0.22 / 0.50 / 0.78, y ≈ 0.66–0.68, width 0.26, aspect 4:3 tall | same | three cards said (06:31); positions chosen |
| Corner radius | 16% of card width | 0 | rounded said (05:35) |
| Soft edge | 10 px feather + halo (bigger blurred copy, 55%) | none | said (05:56–06:28) |
| Entrance | same overshoot curve as the keyword, ~4 frames apart | 0.9 → 1 + rise, ~4 frames apart | said (07:50–08:43) |
| Blur | 16 px → 0 over the entrance | 8 px → 0 | said (09:54) |
| Exposure | gain ×4 → ×1 over the entrance | none | said (10:02) |
| Start | ~0.15 s after the keyword | same | "fluid, sequential" said (09:34) |
| Layer | behind the text, above pixels and guide | same | said (08:45, 13:52) |

## Pixels and guide line

| Parameter | Faithful | TripleOneBars | Source |
|---|---|---|---|
| Pixels | on: 8 curves from four sides | **off** (particles are banned; on only if Ahmed approves) | said (10:47–12:58) |
| Pixel block | 12 px (mosaic), stroke 2 px at 1/12 res | — | Mosaic said (12:00); size chosen |
| Trail | head eases in over 0.7 s, tail lags 0.25 s, paths start 0.05 s apart | — | Trim Paths said (11:28) |
| Jitter | re-randomised every 2 frames | — | Turbulent Displace said (12:00) |
| Guide line | 6 px curve under the cards, accent colour, draws on over 0.6 s and holds | 6 px, chalk `#F4F4F4` | said (15:13) |

## Camera and plate

| Parameter | Value | Source |
|---|---|---|
| Keys | 1.6× centred on the face (y 0.32) → 0.92× centred, expo ease-out | null + scale/position said (13:07); "fast at first, then slows" (13:36); values chosen |
| Plate | when scale < 1: solid of the frame-border colour (`background: auto`), footage masked with a 2% inset, 5% feather | said (14:02–15:11) |
| Motion blur | 3 sub-frames, 180° shutter (`motion_blur: 1` turns it off) | said (16:06) |

## Sound

| Event | File | Level | Source |
|---|---|---|---|
| Each camera move with a scale change > 5% | whoosh | −8 dB | said (16:31) |
| Each text element entrance | UI pop | −14 dB | said (16:33) |
| Each card entrance | UI pop | −16 dB | said |
| Pixels start | tick | −16 dB | "every one of these moves gets its own sound" (13:01) |
| Voice | source | 0 dB | — |
| Music | optional bed, looped | −20 dB, 1 s fade-out | said (16:39); level chosen |

`synth:whoosh|ui|tick` are ffmpeg-made placeholders for tests. Final edits use licensed sounds: ChatCut
`submit_sound` or library SFX (MMAudio weights are non-commercial).
