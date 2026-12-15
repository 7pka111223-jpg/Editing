# Pixel style in DaVinci Resolve

**Status: not tested.** No Resolve install was available when this was written (cloud container). The steps
use standard Resolve 18/19 tools (Edit page, Fusion, Fairlight, Color). Values come from `style-spec.md`;
timestamps (mm:ss) point to the tutorial technique each step reproduces (`source-breakdown.md`).

Two routes:
- **Hybrid (recommended, fastest):** render the graphics with `pixel_style.py --overlay-only` (ProRes 4444 with
  alpha), grade + camera move in Resolve.
- **Native:** build everything in Fusion. Slower to set up; save the result as a Fusion macro/template.

## 0. Project setup
- Timeline 1080×1920 (Shorts/Reels) or 1920×1080, frame rate = source.
- Project Settings > Image Scaling: *Scale entire image to fit*.
- Put the talking head on V1. Keep the transcript open (word times decide every keyframe).

## 1. Hybrid route
1. `python3 scripts/pixel_style.py spec.json --words talk.words.json --overlay-only` → `<out>.overlay.mov`.
   Spec times are source seconds: place the overlay so its first frame sits on the same source frame as
   `start` (Resolve: drop the clip, then line it up by timecode or by the first keyword's word).
2. Import the MOV, put it on **V2** above the talking head. Inspector > Composite Mode: Normal (alpha is
   read automatically; if not, right-click clip > Clip Attributes > Alpha mode: Straight).
3. Do **section 2 (grade)** and **section 5 (camera)** on V1 only. The overlay stays still on screen, as in the
   tutorial where text and cards live above the camera move (13:07).
4. Sound: section 7. The renderer can also write the SFX-only mix: render normally with `"voice": false`
   and use the audio track.

## 2. Grade (00:32–00:40: "contrasty, blacks really black, saturated")
Color page, one node on V1:
- Primaries: Contrast 1.12, Pivot 0.435, Saturation 64 (≈ ×1.28), Lift master −0.02.
- Curves: pull the bottom point right to 0.06 in / 0 out (crushes the darkest 6% to black); soft knee at
  0.88 → 0.92 for highlights.
- Keep skin out of clipping: check the vectorscope skin line. TripleOneBars: same node, Saturation 58.

## 3. Text (00:57–04:45)
Fusion page on an empty Fusion Composition (Effects > Toolbox) on V3, length of the beat.
- One **Text+** per role: `line` (white, Inter Black 7% of height in the faithful look, Bebas Neue in TOB),
  `keyword` (accent `#FF2D2D` faithful / `#E10600` TOB, 2.2× the line size), `sub` (light grey, 55% of the
  line size; TOB uppercase with 0.06 em tracking).
- **Line and sub, word by word:** Text+ > Modifiers tab > *Follow*. Delay 2–3 frames per character group,
  animate Position Y offset +0.026 → 0, Opacity 0 → 1, and Softness (Blur via the *Shading* element's Softness)
  8 → 0 over 8 frames. Faithful: each word rises in. TOB: same, but keep the easing linear-out (no overshoot).
- **Keyword pop (faithful only):** Transform node after the keyword Text+. Size keyframes on the keyword's
  word time: 0 → 1.18 at +6 f (0.19 s at 30 fps) → 0.96 at +13 f → 1.0 at +14 f. In the Spline editor set the
  first key Ease-Out, others smooth. TOB: Size 1.0 constant, Opacity 0 → 1 over 10 frames.
- **Keyword glow (faithful only):** Text+ → *Glow* (Effects > Light > Glow) blended Additive, Glow Size 5% of the
  glyph height, then a second Glow at 16%. Keyframe Glow Gain: 0 at the word, peak at +6 f, back to 0 at
  +23 f (≈0.55 s after the peak). TOB: no glow node.

## 4. Video cards (05:28–10:47)
For each card clip (b-roll), on its own track above the talking head:
1. Inspector > Transform: zoom so the clip fills a 0.26-of-width box, 3:4 aspect; Cropping to that box.
2. Rounded corners (faithful): open the clip in Fusion, MediaIn → Merge with a *Rectangle* mask, Corner
   Radius 0.08, Soft Edge 0.002. TOB: Corner Radius 0 (square).
3. Halo (faithful): duplicate the rectangle into a *Background* node (white, 55% alpha), Blur 14 px behind the
   card. TOB: none; a 2 px chalk `#F4F4F4` border instead (Rectangle with Border Width) if you want an edge.
4. Entrance: Transform Size 0 → 1.18 → 0.96 → 1 like the keyword (faithful) or Size 0.92 → 1 + Opacity
   0 → 1 over 10 frames (TOB). Start 0.15 s after the keyword; next card 4 frames later.
5. Footage inside the card starts at the clip's interesting moment (`clip_start` in the spec).

## 5. Camera: zoom on the face, then pull out (13:07–14:30)
Edit page, V1 Inspector (or put V1–V2 in a compound clip first if the overlay should move too; the tutorial
moves only the footage):
- At the beat start: Zoom 1.6, Position Y so the face sits at 32% from the top.
- At +2.2 s: Zoom 0.92 (smaller than the frame), Position centred.
- Keyframe curve (right-click keyframe > *Ease Out*, then open the curve editor and drag the first handle
  long): very fast at first, slow at the end ("very fast zoom in the very beginning, then slows down", 13:36).
- **Background plate** (14:09): because Zoom < 1 reveals the edges, add a *Solid Color* generator on V0
  below, colour picked from the room's background ("same color as background"). Then on V1 add a Fusion
  Rectangle mask, size = frame minus 2%, Soft Edge 0.05, so the footage edge feathers into the solid.
- Motion blur on the move: Color page > Motion Effects > Motion Blur, Motion Est. *Better*, Blur 50 (or
  Fusion *Transform* with Motion Blur on, Quality 3, Shutter Angle 180).

## 6. Pixel trails and guide line (10:47–13:04, 15:00–16:16)
Faithful only. In TOB these are off by default (particles are banned; see `tripleonebars.md`).
- **Pixel trail:** Fusion: *Polygon* (open, stroke only, Border Width 0.004) drawn as a curve from the frame
  edge toward the keyword. Animate *Length* 0 → 1 over 0.7 s from the keyword time (Write-on), and *Start*
  0 → 1 from +0.25 s (the tail follows). Make it blocky with ResolveFX *Mosaic Blur* (12 px cells), or with a
  Transform at Size 1/12 followed by a Resize back ×12 with Filter Method *Nearest Neighbor*. Add a *Displace*
  driven by a *Fast Noise* (Detail 0, Seethe Rate 4) at strength 0.002 for the jitter. Colour = accent. Two or
  three trails, each started 0.05 s apart.
- **Guide line:** another open Polygon, Border Width 6 px, accent (faithful) / chalk (TOB), write-on over
  0.6 s starting 0.3 s after the keyword, held until the beat ends.

## 7. Sound (16:16–17:18: "whenever something moves it gets a sound")
Fairlight page, three SFX tracks under the voice:
| Event | Sound | Level |
|---|---|---|
| camera pull-out | whoosh, starting with the move | −8 dB |
| keyword / text pop-up | short UI pop or click | −14 dB |
| each card | UI pop, quieter | −16 dB |
| pixel trails | soft tick per trail | −16 dB |
Music bed −20 dB under the voice, ducked: Fairlight > Dynamics on the music bus, Sidechain from the voice
(threshold −30 dB, ratio 3:1). Final limiter on the main bus at −1 dBTP. Use licensed SFX (ChatCut
`submit_sound`, your library); the renderer's synth sounds are test placeholders.

## 8. Before you export
- Play the beat at full speed: face visible at the start, text readable, nothing covers the mouth.
- Check every SFX lines up with its move (scrub with audio scrubbing on).
- Deliver: H.264/H.265, 1080×1920, Data Levels Auto, audio AAC 320 kbps. Keep source media untouched;
  export to a new path.
