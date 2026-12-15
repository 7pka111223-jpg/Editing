---
name: pixel-style
description: Use when asked to edit a talking-head video in the "pixel style" (Vlad Sateev / editorvlad masterclass), or for its parts - word-by-word text with one popping red keyword, video pop-up cards, red pixel trails, zoom on the face then pull-out onto a background plate, a sound effect on every move - with FFmpeg or DaVinci Resolve.
---

# Pixel style

A talking-head look from Vlad Sateev's tutorial "This New Pixel Style Is Taking Over" (YouTube
`CmM7GLr6j60`, 2026-10-26). Core idea, in his words: "clean... you can always see the subject right away",
"really contrasty", saturated, and "whenever something moves it gets a sound".

**Built from the tutorial's narration only** (video and thumbnail were blocked by the proxy). Techniques and
timing words are his; pixel sizes, colours and durations are chosen defaults. See
`references/source-breakdown.md` before claiming a value is "from the video".

## The six moves (one beat = one sentence)
| Move | What happens | Tutorial |
|---|---|---|
| Grade | contrast up, blacks crushed, saturation up | 00:32 |
| Text | sentence builds word by word; one keyword pops big in red; small sub-line under it | 00:57–04:45 |
| Cards | 2–3 video cards pop in on the keyword, a few frames apart | 05:28–10:47 |
| Pixels | blocky red trails write on from the edges toward the keyword | 10:47–13:04 |
| Camera | starts zoomed on the face, pulls out fast-then-slow onto a plate the colour of the background; motion blur | 13:07–14:30 |
| Sound | whoosh on the pull-out, UI pops on text and cards, ticks on pixels | 16:16–17:18 |

## Quick start (FFmpeg route)
```bash
S=.claude/skills/pixel-style/scripts/pixel_style.py
python3 $S spec.json --words talk.words.json --preview 1.3     # check a still first
python3 $S spec.json --words talk.words.json                   # full render with sound
python3 $S spec.json --words talk.words.json --overlay-only    # alpha MOV for Resolve
bash .claude/skills/pixel-style/scripts/make_test_media.sh /tmp/px   # synthetic test media
```
Spec format, workflow and plain-ffmpeg recipes: `references/ffmpeg.md`. Example: `examples/demo.json`.

## Choose the variant first
- TripleOneBars video → `"variant": "tripleonebars"` (no overshoot, no glow, no pixels, square cards,
  `#E10600`, Bebas Neue). Pixel trails only with Ahmed's yes. Details: `references/tripleonebars.md`.
- Client / other brand asking for this look → `"variant": "faithful"`.

## Workflow
1. Word-timed transcript of the source (Deepgram, or `scripts/transcribe.py`).
2. Beat sheet: per sentence pick the line, the ONE keyword, the sub, the card clips. Not every sentence gets a
   beat; space them out so the face carries the rest.
3. Write the spec with `word:` times. Preview stills at the keyword, keyword + 0.4 s and the beat's end.
4. Full render. Contact sheet + `volumedetect`/`silencedetect` check (commands in `references/ffmpeg.md`).
5. Replace synth SFX with licensed sounds (ChatCut `submit_sound` or a library; MMAudio weights are
   non-commercial).

DaVinci Resolve route (native or hybrid with the overlay MOV): `references/resolve.md` (untested).

## References
- `references/source-breakdown.md`: what the tutorial says, with timestamps; one-offs not to copy.
- `references/style-spec.md`: every parameter, faithful vs TOB, said vs chosen.
- `references/ffmpeg.md`: renderer spec + tested plain-ffmpeg recipes.
- `references/resolve.md`: step-by-step Fusion / Color / Fairlight.
- `references/tripleonebars.md`: brand conflicts and overrides.

## Common mistakes
- More than one keyword per beat, or a keyword that isn't the word the speaker stresses.
- Cards or text over the mouth/eyes: the style's first rule is "you can always see the subject".
- Pull-out with linear easing: it must be fast at the start and slow at the end.
- Zoom below 1 with no background plate (black edges show).
- Silent moves: every element that moves gets a sound, quiet under the voice.
- Using the faithful variant on a TripleOneBars video.
- `--overlay-only` contains no footage, grade or camera move; do those in the editor.
- Delivering synth placeholder SFX.
