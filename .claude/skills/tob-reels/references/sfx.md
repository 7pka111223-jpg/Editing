# SFX

About 10 per reel, each on a graphic event. Roles: `pop` (card in), `tick` (counter), `ding` (level or right answer), `buzz` (wrong), `whoosh` (whip), `riser` (before a reveal), `impact` (hook, frame 0), `click` (UI), `shutter` (freeze). Entries in `reel.sfx`: `{t, role}`; templates carry a starting set per format.

- **Fresh machine:** `$PY .claude/skills/tob-reels/scripts/sfx_kit.py fetch` builds `assets/sfx/manifest.json` + `CREDITS.md` and downloads the audio to `TOB_MEDIA/sfx/` (audio never enters git). `mix.py` needs those files; run fetch before the first mix.
- Sources: CC0 or CC-BY only, ≤ 3 s, from Openverse (freesound); each licence is re-verified by Openverse ID before download. Credits for CC-BY items are in `assets/sfx/CREDITS.md`; keep them when publishing.
- `mix.py` aligns each cue's onset on `t` and sets a per-role peak level; both masters are loudnormed to −14 LUFS with true peak ≤ −1 dBTP.
- Done when the board lists SFX for every graphic that enters, and the mixed master was listened to or its onsets measured.
