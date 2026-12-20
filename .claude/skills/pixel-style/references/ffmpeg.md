# Pixel style with FFmpeg

Two routes:
1. **`scripts/pixel_style.py`** (recommended): the whole look from one JSON spec. ffmpeg decodes, grades and
   encodes; numpy + Pillow draw the graphics; ffmpeg mixes the sound. Needs Python 3, numpy, Pillow, ffmpeg.
2. **Plain ffmpeg filter graphs** (below): grade, pull-out zoom, keyword pop and SFX in one command, when you
   don't need cards, pixels or the glow.

## 1. The renderer

```bash
S=.claude/skills/pixel-style/scripts/pixel_style.py
python3 $S spec.json --words talk.words.json --preview 1.3   # one still -> <out>.1.30.png; look at it
python3 $S spec.json --words talk.words.json                 # full render with sound -> spec "out"
python3 $S spec.json --words talk.words.json --overlay-only  # graphics with alpha -> <out>.overlay.mov
```

- All times are **source seconds**. `"word:video"` = start of the first "video" after `start`;
  `"word:video#2"` = the second one; `"word:video-0.05"` / `"+0.2"` shift it. Needs `--words` (Deepgram-shaped
  JSON, as Deepgram or `scripts/transcribe.py` write it, or a plain list of `{word,start,end}`).
- Relative paths in the spec are relative to the spec file. It refuses to write over the source.
- Speed (4-core CPU, 1080×1920): ~0.5 s per frame with 3× motion blur (7 s clip ≈ 1 min 45 s); about a
  third of that with `"motion_blur": 1`. Previews take a few seconds.
- `--overlay-only` writes ProRes 4444 with alpha (`yuva444p`): text, cards, pixels, guide line, **no footage,
  no grade, no camera move**. Use it to finish in DaVinci Resolve (`resolve.md`, hybrid route).
- Test media: `bash .claude/skills/pixel-style/scripts/make_test_media.sh /tmp/px` makes a synthetic talking
  head and three card clips; then copy `examples/demo.json` next to them.

### Spec reference

```jsonc
{
  "source": "talk.mp4",            // talking head (any size; cover-fit to "size")
  "out": "talk_pixel.mp4",
  "variant": "faithful",           // or "tripleonebars" (see tripleonebars.md)
  "style": {"accent": "#FF2D2D"},  // optional overrides of any variant key
  "start": 12.0, "end": 19.0,      // source seconds to render
  "size": [1080, 1920], "fps": 30, // fps defaults to the source's
  "grade": {"contrast": 1.12, "saturation": 1.28, "brightness": -0.02, "crush": 0.06},
  "camera": [                      // scale > 1 punches in; < 1 shows the background plate
    {"t": 12.0, "scale": 1.6, "x": 0.5, "y": 0.32},
    {"t": 14.2, "scale": 0.92, "x": 0.5, "y": 0.5, "ease": "expo"}   // expo | cubic | inout | linear
  ],
  "background": "auto",            // or "#0A0A0A"; plate_inset 0.02, plate_feather 0.05 (fractions)
  "text": [                        // role: line | keyword | sub; optional size, color, font, x, tracking
    {"role": "line", "text": "How to animate a proper", "t": "word:how", "y": 0.27, "out": 18.4},
    {"role": "keyword", "text": "video", "t": "word:video", "y": 0.355, "out": 18.4},
    {"role": "sub", "text": "in After Effects", "t": "word:after", "y": 0.44, "out": 18.4}
  ],
  "cards": [                       // clip or still image; w = fraction of width; aspect h/w (default 4/3)
    {"clip": "b1.mp4", "clip_start": 3.0, "t": "word:video+0.15", "x": 0.22, "y": 0.66, "w": 0.26, "out": 18.2}
  ],
  "pixels": {"t": "word:video", "block": 12, "width": 2, "travel": 0.7, "lag": 0.25, "stagger": 0.05,
             "jitter": 1.0, "enabled": true, "paths": [[[0.0, 0.55], [0.3, 0.6], [0.5, 0.58]]]},
  "guide": {"t": "word:video+0.3", "path": [[0.04, 0.80], [0.50, 0.93], [0.96, 0.76]], "width": 6, "hold": true},
  "motion_blur": 3,
  "sound": {
    "voice": true, "voice_db": 0,
    "music": "bed.wav", "music_db": -20,
    "auto": {"whoosh": "sfx/whoosh.wav", "ui": "sfx/pop.wav", "pixels": "sfx/tick.wav",
             "whoosh_db": -8, "ui_db": -14, "pixels_db": -16},
    "sfx": [{"file": "sfx/hit.wav", "t": 15.0, "gain_db": -10}]
  }
}
```
Paths in `pixels.paths` and `guide.path` are 0–1 fractions of the frame: 3 points = quadratic Bezier,
4 = cubic, anything else = polyline. `"synth:whoosh"`, `"synth:ui"`, `"synth:tick"` are generated placeholders
for tests only.

### Workflow for a real clip
1. Word-timed transcript of the **source** (Deepgram `ar-EG`/`en`, or `scripts/transcribe.py`).
2. Pick one sentence per beat. Line = the sentence minus its key word; keyword = the one word that matters
   (one per beat); sub = the qualifier. Card clips = what the sentence talks about (b-roll skill finds them).
3. Times: line on its first word; keyword and pixels on the keyword; cards 0.15 s later, ~4 frames apart;
   guide line 0.3 s after the keyword; camera pull-out from the beat's start.
4. `--preview` at the keyword time, at keyword + 0.4 s and at the end. Check the face stays visible.
5. Full render, then a contact sheet and a sound check (below). Keep media out of git.

### Checking a render
```bash
ffmpeg -v error -i out.mp4 -vf "select='eq(n,0)+eq(n,20)+eq(n,38)+eq(n,47)+eq(n,90)',scale=270:-1,tile=5x1" -frames:v 1 sheet.png
ffmpeg -hide_banner -nostats -i out.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean|max"
ffmpeg -hide_banner -nostats -i out.mp4 -af silencedetect=n=-45dB:d=0.05 -f null - 2>&1 | grep silence_
```

## 2. Plain ffmpeg recipes (tested 2026-12-15, ffmpeg 6.1, on the synthetic clip)

### Grade + pull-out zoom + keyword pop, one pass
```bash
FONT=/usr/share/fonts/opentype/inter/Inter-Black.otf   # Bebas: design/tripleonebars/fonts/BebasNeue.ttf (+ expansion=none; the .woff2 falls back to serif on Windows ffmpeg)
ffmpeg -i talk.mp4 -t 4 -filter_complex "\
[0:v]eq=contrast=1.12:saturation=1.28:brightness=-0.02,curves=all='0/0 0.06/0 0.5/0.48 0.88/0.92 1/1',\
zoompan=z='1+0.6*exp(-3*it)':x='iw/2-iw/zoom/2':y='max(0,min(ih-ih/zoom,ih*0.32-ih/zoom/2))':d=1:s=1080x1920:fps=30,\
drawtext=fontfile=$FONT:text='VIDEO':fontcolor=0xFF2D2D:x=(w-text_w)/2:y=h*0.355-text_h/2:\
fontsize='max(1,240*if(lt(t,1.2),0,if(lt(t,1.389),1.18*sin((t-1.2)/0.189*PI/2),if(lt(t,1.515),1.18-0.22*(t-1.389)/0.126,if(lt(t,1.65),0.96+0.04*(t-1.515)/0.135,1)))))':\
alpha='if(lt(t,1.2),0,1)'[v]" -map "[v]" -map 0:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac out.mp4
```
- `zoompan` with `d=1` is a per-frame zoom on video; `it` is input time. `1+0.6*exp(-3*it)` starts at 1.6× on
  the face and settles fast then slow (the speed graph at 13:36). It can only punch in (zoom ≥ 1): for the
  scaled-down plate use the renderer.
- The keyword pop: replace 1.2 with the keyword's time; 0.189, 0.126, 0.135 are the 42%/70%/100% segments of
  0.45 s. For TripleOneBars use `fontsize=240` fixed and `alpha='clip((t-1.2)/0.35,0,1)'` (no overshoot).
- Checked: frames at 0, 0.68, 1.28, 1.40, 1.52, 3.0 s show the pull-out and 0 → bigger → smaller → final.

### Sound effects on the beats
```bash
ffmpeg -i out.mp4 -i whoosh.wav -i pop.wav -i pop.wav -filter_complex "\
[1:a]volume=-8dB,adelay=0|0[w];[2:a]volume=-14dB,adelay=1200|1200[u1];[3:a]volume=-16dB,adelay=1350|1350[u2];\
[0:a]aresample=48000[v];[v][w][u1][u2]amix=inputs=4:normalize=0:duration=first,alimiter=limit=0.95[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k out_sfx.mp4
```
`adelay` is in ms (one value per channel). `normalize=0` keeps the voice at its level; `duration=first` ends
the mix with the voice track (put the voice first). Checked: the pops are present at 1.20 s and 1.35 s.

Placeholder sounds for tests:
```bash
ffmpeg -f lavfi -i "anoisesrc=d=0.6:c=pink:a=0.6,highpass=f=300,lowpass=f=5000,afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.25" -ar 48000 -ac 2 whoosh.wav
ffmpeg -f lavfi -i "sine=f=1800:d=0.09,volume=0.6,afade=t=out:st=0.02:d=0.07" -ar 48000 -ac 2 pop.wav
```

### What plain ffmpeg can't do well here
Rounded cards with a soft halo, the glow, per-word text entrances and the pixel trails need per-frame drawing:
use the renderer (or Resolve). `overlay` of a pre-rendered alpha MOV is the bridge:
`ffmpeg -i graded.mp4 -i out.overlay.mov -filter_complex "[0][1]overlay=format=auto" ...`
