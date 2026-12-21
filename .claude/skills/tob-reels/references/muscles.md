# Muscles

`reel.muscles[]`: `{mode: "body"|"figure", muscle, view?, side?, in, out}`. Muscle ids and English/Arabic names: `assets/muscles.json`. Target muscle: Triple Red with glow; assisting muscles: chalk at 35 % opacity.

## Choose the mode
- **figure** (`anatomy` component, graphite body, chalk outline, label card): any muscle, any coach, any reel. **Always** for Farah, Rowaida, Donia and every `ladies-only-promo`; `validate.py` rejects on-body there with a clear message.
- **body** (polygons on the coach, multiplied red at 55 % plus glow, masked by the matte): Bebo and Sameh only, upright front or ¾ shots, only for muscles with a template in `assets/body_templates.json`: quads, biceps, front-delts, chest, lats. `validate.py` rejects other muscles as on-body.

## Track and guard
`$PY $S/muscles_track.py projects/<name>/reel.json` tracks every `body` beat (MediaPipe pose on `work/plate`) into `work/muscles/<muscle>_<in>.json`. One beat: `muscles_track.py --plate <TOB_MEDIA>/<name>/work/plate --muscle quads --in 3.0 --out 6.5`.

MediaPipe stays confident on wrong skeletons, so confidence is never used. The guard is geometric: bone-length jumps, left/right flips, inverted torso, side/back facing. If `ok_ratio < 0.9` (or the track is missing), `build.py` renders that beat as the anatomy figure (the muscle's first `views` entry, `side: "left"` unless the beat gives one) and records the reason in `work/fallbacks.json`; the board prints it.

Back views, handstands, levers and flags therefore end up as the figure. Tell the user which beats fell back and why; do not retry to force an on-body result.

## Arabic names
The Arabic strings in `assets/muscles.json` are drafts. The coach confirms them before a reel with Arabic labels ships (`label_lang: "ar"` or `"both"`); until then use `"en"`.
