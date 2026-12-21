# Storyboard

Two outputs, both from `scripts/storyboard.py`:

- `$PY $S/storyboard.py shotlist <format> --name <name>` before filming: `projects/<name>/shotlist.md` (locked phone or gimbal-follow per beat, coach on left or right third, 3 s clean plate per cut-out beat, lines to say, Osmo Nano angle with clap sync, iPhone 4K 30 fps HDR off AE/AF lock).
- `$PY $S/storyboard.py board projects/<name>/reel.json` before rendering: `TOB_MEDIA/<name>/storyboard/index.html` (one still per beat: time, caption, components, muscle, SFX, claim source) and `projects/<name>/board.md`. The board also prints every muscle fallback from `work/fallbacks.json`.

Review the board before showing it: hook at `t: 0`, nothing in a keep-out zone, claim sources filled (author, year, journal), fallbacks explained, CTA keyword matches the template and the handle is `@tripleonebars`. Show the user the board and the list of claims for the coach. **Approval is explicit and in words; changes mean edit `reel.json`, re-run `validate.py`, regenerate the board.**
