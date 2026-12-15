# Pixel style vs. TripleOneBars

The repo's rule: every on-screen graphic uses TripleOneBars (`design/tripleonebars/`) unless the video is for
a client or another brand. The pixel style, as taught, breaks several TOB bans. So the renderer has two
variants.

## Which variant
| Video | Variant | Why |
|---|---|---|
| TripleOneBars reels, ads, coach videos | `"variant": "tripleonebars"` | brand rules win |
| Client or other-brand work that asks for "the pixel style" | `"variant": "faithful"` | the look as taught |
| A TOB test of the full look | `"tripleonebars"` + `"style"` overrides | only after Ahmed approves the exception |

## Conflicts and what the TOB variant does
| Pixel style (faithful) | TOB ban / rule | TOB variant |
|---|---|---|
| Keyword pops with overshoot 0 → 1.18 → 0.96 → 1 | no bounce, calm motion | fades/rises in, no overshoot |
| Glow on the keyword (Deep Glow) | no glows | no glow |
| Pixel trails | no particles | **off** (`pixels.enabled` false) |
| Rounded cards with white halo | square corners, no soft template looks | square cards, no halo |
| Accent `#FF2D2D`, Inter Black display | Triple Red `#E10600` only accent, Bebas Neue display | `#E10600`, Bebas Neue line + keyword, Inter Bold uppercase tracked sub |
| Exposure flash on cuts | no flashes | not used |
| Red guide curve | one accent only, used sparingly | chalk `#F4F4F4` guide line |

What stays the same in both: the grade (contrast + saturation + crushed blacks), zoom on the face then
pull out with fast-then-slow easing, background plate, the text hierarchy (line / keyword / sub), cards
entering on the keyword, SFX on every move. These carry most of the style.

## Turning one thing back on
Overrides go in the spec's `"style"` block or the element itself, e.g. pixel trails in a TOB video:
```json
"variant": "tripleonebars",
"pixels": {"t": "word:video", "enabled": true}
```
Do this only with Ahmed's yes for that video, and note it in the delivery message.

## Captions and other MGs in the same video
Keep TOB captions (t1motion, ChatCut Design Style "TripleOneBars") off the beats that carry pixel-style
text, so two text systems never show at once.
