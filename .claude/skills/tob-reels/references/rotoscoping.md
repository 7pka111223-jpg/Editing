# Rotoscoping and prep

`scripts/prep.py <reel.json>` extracts the plate (1080x1920, 30 fps CFR, SDR BT.709; VFR and HDR phones are normalised) and the cut-outs into `TOB_MEDIA/<name>/work/{plate,cut,matte}`. Cut-outs are needed for depth-sandwich titles (`depth: "behind"`), effects (tint, outline) and quiz reveals, and only inside `plate.cutout_ranges`.

- Mattes: RobustVideoMatting through `scripts/matte.py` (people, automatic) is the default. `plate.matte: "sam"` plus `plate.sam_args` uses SAM 2.1 through `scripts/roto.py` (one of several people, objects, or when RVM grabs too much). Interpreter: `TOB_ROTO_PY`, default `vendor/.venvs/roto/bin/python` (Windows: `vendor\.venvs\roto\Scripts\python.exe`). `roto.py --device auto` picks cuda, then mps (Apple Silicon), then cpu.
- Roto loop for several people: `roto.py in.mp4 --grid f0.png`, look, pick points, `--check chk.png`, then put the prompts in `plate.sam_args`.
- Theory and ffmpeg compositing recipes: `PLAYBOOK.md` §4.7 (routes) and §4.7e (recipes), linked from the repo root: [PLAYBOOK §4.7](../../../../PLAYBOOK.md).
- Depth order, back to front: plate, `behind` layers (title), cut-out (person), `cutout` layers, `front` layers, captions. Effects act on the cut-out. Body-muscle highlights sit in the plate's camera transform, masked by the matte.
- Shooting tips for clean mattes: phone **locked** (tripod or gimbal off), 4K 30 fps, HDR off, AE/AF lock, and **3 s of empty background (clean plate)** before the coach steps in. Plain contrasting background, no one walking behind. See [shooting.md](shooting.md).
- Done when `work/cut` has a PNG for every frame in each cut-out range and a contact check of 3-4 frames shows no halo or missing arms.
