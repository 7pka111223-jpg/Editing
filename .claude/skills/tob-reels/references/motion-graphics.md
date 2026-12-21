# Motion graphics

Components live in `engine/components/*.js`; a layer is `{id, component, depth: behind|cutout|front, in, out, props, holds_screen?, caption_y?}` in `reel.json`. Catalogue letters refer to `docs/research/mg-tools/jeff-mg-catalogue.md`. Brand rules: TOB tokens only (Triple Red `#E10600`, onyx, steel, graphite, white, bone, chalk), glow allowed in those colours, no gradients on UI chrome, corners 0-4 px, no overshoot, enter = fade + rise 50→0 px + blur 8→0 over 0.35 s, exit = 0.3 s fade + 20 px lift. Fonts: Bebas Neue, Inter, JetBrains Mono, Cairo 900.

| Catalogue element | Component | Props |
|---|---|---|
| A1 tier list board (levels) | `level-ladder` | `teaser`, `reveal_at:[s,s,s]`, `highlight`, `thumbs?` |
| A5 rank medal | `badge` (three.js) | `text` ("#1" or a level) |
| B1 section banner | `banner` | `text`, `sub?`, `y?` |
| B3 behind-subject title | `title`, `depth:"behind"` | `text`, `y?` |
| B4 callout + arrow | `callout` | `kind: line\|arrow\|x\|ring`, `points` |
| B5 name card | `name-card` | `name`, `role` |
| B7 verdict (X / check) | `callout` kind `x`, `quiz` | see quiz |
| C1 evidence card | `evidence-card` (`holds_screen`) | `claim_index` (reads `claims[i]`: author, year, journal) |
| C4 glass counter card | `glass-card` (three.js) | `to`, `from?`, `dur?`, `label?`, `unit?` |
| C5 odometer | `counter` mode odometer | `from`, `to`, `unit`, `mono`, `dur` |
| C7 before/after | `counter` mode split | `before_t`, `after_t`, `labels?` |
| C8 offer stack | `offer-cta` | `headline`, `keyword` (prints `DM "KEYWORD"` + `@tripleonebars`) |
| D3 timer / reps HUD | `hud` | `kind: timer\|reps`, `start`, `end`, `x?`, `y?` |
| E2/E3 muscle | system layer from `muscles[]`; `anatomy` figure | [muscles.md](muscles.md) |
| E5/E6 flash, tint, outline | `effects[]` (`tint\|outline\|flash`) | `color` (red\|chalk\|white), `width`, `glow`, `in`, `out` |
| quiz | `quiz` | `question`, `answer`, `correct`, `reveal_at`; build adds tint (wrong) or outline (right) at `in + reveal_at` |
| picture-in-picture | `pip` | `src_t_in`, `src_t_out`, `x`, `y`, `size` (inside safe area) |
| G1 pinned label | `tracked` | `track`, `child:{component, props}`; see `scripts/track_plane.py` |
| camera punch-in / whip | `camera[]` | `t`, `scale`, `cx`, `cy`, `move: cut\|smooth\|whip`, `dur` |

Layers that cover the frame (evidence card, glass card) set `holds_screen: true` so captions hide. Keep to about 10 SFX per reel, one per graphic event ([sfx.md](sfx.md)).

## Out of scope
Particles, cartoon or sticker effects, gradient chrome, colours outside the tokens, X-ray reveals, a person puppet rig. Say so and offer the nearest component.

## Premium 3D (optional)
Tesseract for glossy metal or frosted glass: [tesseract.md](tesseract.md). The HTML components above are the default; use Tesseract only when the user asks for that look.
