# Source breakdown: "This New Pixel Style Is Taking Over — Complete MasterClass (PR & AE)"

- **Video:** Vlad Sateev (@editorvlad), https://youtu.be/CmM7GLr6j60, 17:18, uploaded 2026-10-26.
- **Software in the tutorial:** Premiere Pro (start, sound design, end), After Effects (all animation),
  TextEvo (free AE text-animation plugin), Deep Glow (AE glow plugin), Epidemic Sound (SFX + AI music assistant).
- **How this was studied (2026-12-15):** from the video's full timed narration (495 cues, via a transcript
  service) and its chapter list. The video file and its thumbnail could **not** be downloaded in the cloud
  container (proxy 403 on `www.youtube.com` and `i.ytimg.com`), so **no frame of the video was seen**. Every rule
  below is what the narration says; every pixel value in `style-spec.md` is a chosen default, not a
  measurement. To measure the real values, get the video into a session that can read it (Ahmed uploads it, or
  the YouTube hosts are added to the "Editing" environment) and run `rea-video survey` on it.

Timestamps are mm:ss in the tutorial.

## Chapters

| Time | Chapter |
|---|---|
| 00:00 | The Pixel Editing Style |
| 00:25 | Breaking Down The Style |
| 00:57 | Text Animation in After Effects |
| 05:28 | Animated Video Pop-Ups |
| 10:47 | Animated Pixels Effect |
| 13:07 | Camera Zoom, Leading Lines & Motion Blur |
| 16:16 | Sound Design in Premiere Pro |

## The style, in the author's words (repeating rules)

| Time | Rule | What it means for an edit |
|---|---|---|
| 00:00–00:05 | "Minimal, high contrast cinematic look. Clean frames and little pixels moving across the screen." | Few elements; red pixel trails are the signature. |
| 00:24–00:30 | Clean: "You can always see the subject right away… The text and the animations are there to support it." | Graphics never cover the face; keep the subject readable. |
| 00:32–00:36 | Contrasty: "The blacks are really black and the shadows are deep." | Grade: lift contrast, crush shadows. |
| 00:36–00:42 | Saturated: "graded nicely, but they are pushed. Nothing looks washed out." | Grade: push saturation. |
| 00:42–00:56 | Leading lines: "One move leads on to the next, so it all feels like one big motion." | Chain every animation so the next starts as the last lands (keyword → cards → pixels → guide line). |
| 08:52–09:03 | The keyword is red, the same red as the pixels: it "ties the frame together". | One accent colour shared by keyword, pixels, guide line. |
| 16:21–16:24 | "Whenever something moves it gets a sound." | Every move has an SFX: zoom → whoosh, pop-ups → UI sounds. |

## Techniques, step by step (After Effects → what this skill does)

### 1. Text block (00:57–04:45)
| Time | Step in AE | Our version |
|---|---|---|
| 01:06–01:20 | Premiere: replace the clip with an AE composition; type three text layers. | Spec `text[]`, three roles: `line`, `keyword`, `sub`. |
| 01:22–01:56 | Font **Inter**. Line text in the middle; the key word ("video") giant, centred, lower; "After Effects" smaller. Triangle-shaped composition. | Roles `line` (64 px), `keyword` (240 px, upper case), `sub` (58 px) at width 1080; stacked centre. |
| 01:56–03:00 | TextEvo on line 1: two keyframes, position starts higher and moves down, animate **by words**, opacity from 0. Text appears in time with the speech (02:12–02:32, he lines it up with the waveform). | Per-word: −40 px → 0, opacity 0 → 1, 0.35 s each, 0.06 s stagger. Times come from the word-timed transcript (`word:X`). |
| 03:08–04:20 | Keyword: scale 0 → overshoot bigger → slightly smaller → final; in the value graph, fast growth then slow settle. | `motion: overshoot`: keys 0 → 1.18 (42%) → 0.96 (70%) → 1.0, over 0.45 s. |
| 04:21–04:45 | "After Effects" line: position from the left, opacity 0, blur ~20, by words. | From −80 px, blur 10 px → 0 (blur 20 in AE units), by words. |

### 2. Video pop-up cards (05:28–10:47)
| Time | Step in AE | Our version |
|---|---|---|
| 05:28–05:55 | New comp 1080×1920, 30 fps. Rounded rectangle; roundness increased. | `cards[]`, corner radius 16% of the card width. |
| 05:56–06:28 | Duplicate the shape bigger behind; adjustment layer with Gaussian blur track-matted to it → soft blurred edge. Continuous rasterize on. | `card_feather` 10 px + a halo (bigger blurred copy at 55%). |
| 06:31–07:48 | Duplicate the precomp three times (video 1, 2, 3), each with its own clip track-matted. | One `clip` per card. |
| 07:50–08:43 | Same scale curve (0 → overshoot → final), copied to all cards, offset a few frames; spread keys if too rigid. | Same overshoot keys; set card `t` ~4 frames apart. |
| 08:45–09:34 | Cards sit behind the text. Keyword turned red; Deep Glow exposure 0 → max at the pop → 0. | Glow from two blurred copies, 0 → peak at the overshoot → 0 about 0.55 s later. |
| 09:34–09:51 | Cards start right after the keyword: "fluid, sequential". | Card `t` = keyword `t` + ~0.15 s. |
| 09:51–10:47 | Cards also animate Gaussian blur max → 0 and exposure ~2 → 0. Caveat: copy effects onto the clip inside so the soft edge survives. | Card blur 16 px → 0 and brightness gain ×4 → ×1 over the pop. |

### 3. Pixels (10:47–13:04)
| Time | Step in AE | Our version |
|---|---|---|
| 10:47–11:28 | Pen tool paths around the frame, stroke only, same red. | `pixels.paths` (default: 8 curves framing the card band from four sides). |
| 11:28–12:00 | Trim Paths: End 0 → 100 (grows), then Start follows (it shrinks away), overlapping. | Trail head = ease(t), tail = head lagging by 0.25 s; travel 0.7 s. |
| 12:00–12:30 | Mosaic + Turbulent Displace → blocky, jittery pixels; stroke width sets pixel size. Start when the keyword appears. | Draw at 1/12 resolution, jitter every 2 frames, nearest-neighbour upscale. `pixels.t` = keyword `t`. |
| 12:33–12:58 | Duplicate the paths in both directions, all four sides. | Default paths do this. |
| 13:52–13:57 | Move pixels to the background "so that it doesn't disturb the videos". | Pixels draw under cards and text. |

### 4. Camera, background plate, guide line, motion blur (13:07–16:16)
| Time | Step in AE | Our version |
|---|---|---|
| 13:04–13:50 | Null; parent everything; position + scale keys. First key zoomed in on the face. Speed graph: very fast at first, then slows; keys moved far apart for a dramatic move. | `camera[]` keys; default 1.6× on the face → 0.92× with expo ease-out. **Interpretation [likely]:** a pull-out (the sound chapter says "Zoom out gets a whoosh", 16:31). |
| 14:02–15:11 | Scale everything down so the person is smaller; a solid the same colour as the background behind; rectangle mask on the footage, negative mask expansion, feather, so the edges melt into the solid. | `background: auto` (median of the frame border) and a feathered inset mask whenever scale < 1. |
| 15:13–15:58 | Guide line: pen path near the cards, the same Trim Paths, "guides viewers". | `guide` (one curve under the cards). |
| 15:59–16:06 | Optional glow on the line ("might be too much"). | Not done. |
| 16:06–16:16 | Motion blur on. | 3 sub-frames over a 180° shutter. |

### 5. Sound (16:16–17:18)
| Time | Step | Our version |
|---|---|---|
| 16:21–16:37 | Zoom out → whoosh; text pop-ups → UI sounds; searched and dropped in Premiere. | `sound.auto`: whoosh on each camera move, UI blip on each text and card entrance, tick on the pixels. |
| 16:39–16:50 | Music from Epidemic's AI assistant. | Not reproduced. Use ACE-Step (`scripts/music.py`) or ChatCut `submit_music`. |
| 16:50–17:10 | Licensing warning: a video was taken down over music. | Record the source of every SFX and music file. |

## One-offs (in the tutorial, not part of the style)
- The exact text ("How to animate a proper video in After Effects"), the three demo clips, the font search,
  keyboard shortcuts, the Epidemic Sound sponsorship and the story about a takedown.
