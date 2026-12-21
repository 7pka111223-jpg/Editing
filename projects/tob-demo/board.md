# Storyboard: tob-demo

Format: technique-breakdown  Coach: Bebo

| # | t | Label | Caption | Components | Muscle | SFX | Claim source |
|---|---|---|---|---|---|---|---|
| 1 | 0 | Hook: the mistake (hook) | أكبر غلطة في LEG EXTENSION | hook-title (title) | - | impact @0s | - |
| 2 | 2.6 | Who | أنا كابتن بيبو | coach-card (name-card) | - | pop @2.6s | - |
| 3 | 6 | The fix | ثبّت ضهرك على الكرسي | fix-banner (banner) | - | pop @6s | - |
| 4 | 9.5 | The cue | اضغط الكوادز لفوق | cue-line (callout) | quads: on-body | click @9.5s, ding @10s | - |
| 5 | 14 | Reps | اعمل 3 SETS من 12 | reps (hud) | - | ding @15.9s | - |
| 6 | 16 | Recap | وانزل بالراحة | - | - | - | - |
| 7 | 19 | CTA | DM QUADS | cta (offer-cta) | - | pop @19s | - |

## What I saw (task 14 demo, stand-in footage, nothing from it is committed)

Footage is Jeff Nippard's `A9OxBT-6Mw0` (internal stand-in; source 5-25 s, copied under TOB_MEDIA). Its own burned-in captions, medals and muscle art show through (top of frame, close-up thighs): those are the footage, not this kit. Masters: `tob-demo_v2.mp4` (with music slot, none supplied) and `tob-demo_no-music_v2.mp4`; the second re-render came after the caption fix below.

Looked at the contact sheet, the safe-zone sheet and 4 stills (t = 1, 6.5, 11, 19.5 s):
- **Captions:** shaped Arabic in Cairo 900, one line, white with dark stroke, sitting in the y 1250-1450 band. English tokens are Bebas uppercase. One red keyword block per phrase (`غلطة`, `بيبو`, `الكوادز`). `اعمل 3 SETS من 12` reads in order. The first render showed `EXTENSION LEG` (two English words reversed in an RTL line); fixed in `captions.js` and re-rendered: now `LEG EXTENSION`.
- **Muscles:** red quad highlight on both thighs on the seated front shot at 10.4-11.5 s (ok_ratio 0.9394). A first 9.5-12.5 s window fell back to the figure (bone-length jump) so the beat window is the passing one. The 9.5 s beat time in the table is the cue callout.
- **Ladder:** LEGENDS, SPARTANS, WARRIORS top to bottom; SPARTANS row has the red bar. It holds the screen (captions hidden while it is up).
- **CTA:** `WANT MORE?` / red block `DM "QUADS"` / `@tripleonebars`; caption `ابعتلي DM دلوقتي`.
- **Keep-out zones:** no TOB graphic or caption in the top 210 px, bottom 420 px, right 140 px or left 60 px. The only text up there is Jeff's own burned-in caption. `STOP THIS` runs close to the left edge at the safe-area line.
- **Palette:** only TOB red, onyx, steel, chalk and white; QA palette report has 1 off-palette pixel (`[255, 0, 0]`) at 17.5 s, a glow edge, within QA tolerance.
- **Not looked at / not measured:** what the music slot does (no music was supplied); the audio by ear.

Second reel, `tob-demo-level` (level-breakdown on a synthetic clip, `projects/tob-demo-level/`): contact and safe-zone sheets show a blurred ladder teaser, then WARRIORS, SPARTANS, LEGENDS highlighted in turn, mixed Arabic/English captions in the band, and the CTA `DM "LEVEL"`. The synthetic ball renders green (the lavfi `geq` fixture keeps luma only); that is the fixture, not the kit.
