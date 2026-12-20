# Rotoscoping tools for agent-driven vertical video (research, 2026-12-20)

Question: which open-source tools that an agent can run from a CLI or Python (no GUI) cut a subject out of
video or a still and give an alpha matte (ProRes 4444 / WebM with alpha), for (1) people and talking heads,
(2) any object picked by a point, box or text prompt, and (3) quick still cutouts?

All facts below were checked against primary sources on 2026-12-20: GitHub READMEs, LICENSE files and
source, `git ls-remote <url> HEAD`, the GitHub API, PyPI JSON, and the Transformers docs sources on GitHub.
Claims that are my own reasoning are marked **(derived)**. Where no upstream number exists, it says
**not stated**. No CPU speed was measured for this note except where a measurement is cited.

---

## 0. Two facts about the environments that change the advice

1. **The user's laptop has an NVIDIA GPU.** `nvidia-smi` on 2026-12-20 shows an **NVIDIA RTX 2000 Ada
   Generation Laptop GPU, 8188 MiB**, driver 596.71, CUDA 13.2, plus an i7-13850HX and 63.7 GB RAM. So the
   laptop can run the CUDA paths (SAM 2.1, MatAnyone 2, RVM in PyTorch) as well as the CPU ones.
2. **Hugging Face is blocked on the laptop's corporate network.** Every request to `huggingface.co`
   (model pages, `/api/models/...`, `/resolve/...`) returned HTTP 503 with the page "Application Blocked…
   Blocked by App Filtering… Parsons corporate policies". These hosts **were** reachable from the laptop:
   `dl.fbaipublicfiles.com` (SAM 2.1 weights, HTTP 200, `sam2.1_hiera_tiny.pt` = 156,008,466 bytes),
   GitHub release downloads (rembg models, MatAnyone 2 weights, HTTP 200), and PyPI. So **on the laptop,
   prefer tools whose weights are on GitHub releases or Meta's CDN**. Anything that only loads from the Hub
   (SAM 3 (gated), BEN2, EfficientTAM, BiRefNet-V2, MatAnyone 2's `from_pretrained`, Grounding DINO via
   Transformers, Remotion's matting models via Transformers.js) works only in the cloud container, which has
   `huggingface.co` allow-listed ([`PLAYBOOK.md` §1](../../PLAYBOOK.md)). Do not route around the filter
   (for example through third-party Hub mirrors); PLAYBOOK §1 says "Never work around the proxy".

---

## (a) Summary recommendation

| Job | First choice | Fallback | CPU (cloud: ~4 cores, 15 GB) | GPU (laptop: RTX 2000 Ada, 8 GB) |
|---|---|---|---|---|
| **Person / talking head** cutout, text-behind-subject, background replace | **RobustVideoMatting** via `scripts/matte.py` (already here; temporal, recurrent, made for people) | **MatAnyone 2** seeded with a first-frame mask for better hair and stability (**non-commercial licence**); `npx hyperframes remove-background` for a quick WebM + hole-cut plate (per-frame u2net, lower quality) | ✅ verified ~7.7 fps at 648×376 ([PLAYBOOK §4.7](../../PLAYBOOK.md)) | RVM: 134 fps HD on an RTX 2060 Super (upstream table) |
| **Any object** (product, pet, hand) picked by **point or box**, tracked | **SAM 2.1** video predictor (`sam2.1_hiera_small`/`tiny`), masks → ffmpeg `alphamerge` | **Cutie** (MIT) propagating a first-frame mask; EfficientTAM (Hub weights, cloud only) | ⚠️ runs (code falls back to CPU), slow, **no upstream CPU figure**: measure on a 2–3 s trim first | ✅ use `hiera_base_plus` or `large` |
| Any object picked by **text** ("the red mug") | **SAM 3** (`Sam3VideoModel` / `Sam3TrackerVideo` in Transformers; detects + tracks from a noun phrase) — **cloud only** (gated Hub weights) | Agent looks at frame 0 and picks a point/box → SAM 2.1; or Grounding DINO tiny (Transformers, cloud) → box → SAM 2.1 | ⚠️ SAM 3 is 848 M params; upstream requires a CUDA GPU for the reference repo; CPU via Transformers **unverified** | ⚠️ laptop can't download it (Hub blocked) |
| **Soft edges** (hair, fur, motion blur) from a hard mask | **MatAnyone 2** (`matanyone2 -i video -m mask0.png`) — **non-commercial** | Commercial-safe: SAM 2 soft logits + a 1–2 px feather in ffmpeg **(derived)** | ⚠️ falls back to CPU in code; speed not stated | ✅ |
| **Still** cutouts (thumbnails, stickers) | **rembg** `-m birefnet-general` (objects) / `birefnet-portrait -dc` (people) — MIT weights from GitHub | `transparent-background` (InSPyReNet); `rembg -m sam` with a point prompt; `npx hyperframes remove-background x.jpg -o x.png` (people) | ✅ ONNX Runtime CPU | ✅ `rembg[gpu]` |

Licence traps, in one line each:
- **MatAnyone / MatAnyone 2**: NTU S-Lab License 1.0, "use for non-commercial purpose" only.
- **rembg's default model `bria-rmbg`** (RMBG-2.0) needs a paid BRIA agreement for commercial use: always
  pass `-m birefnet-…` (or another permissive model) for client or monetised work.
- **SAM 3**: custom "SAM License" — royalty-free and does not forbid commercial use, but forbids
  ITAR/military/weapons uses and binds redistribution to the same terms.
- **RVM**: GPL-3.0 (using it as a tool to make a video is fine; shipping modified code means GPL).
- **Segment-and-Track-Anything**: AGPL-3.0.

---

## (b) Tool cards

HEAD = `git ls-remote <url> HEAD` on 2026-12-20; "last commit" = committer date of that HEAD commit
(GitHub API `repos/<r>/commits/HEAD`).

### RobustVideoMatting (RVM) — people, already in this repo
- **Repo:** https://github.com/PeterL1n/RobustVideoMatting · HEAD `53d74c6826735f01f4406b5ca9075eee27bec094`
  · last commit 2023-03-13 (unmaintained but stable; same pin as [`tools/repos.tsv`](../../tools/repos.tsv)).
- **Licence:** GPL-3.0 ("Code is re-released under GPL-3.0 license", [README](https://github.com/PeterL1n/RobustVideoMatting#readme));
  weights are on the repo's v1.0.0 GitHub release with no separate weights licence stated.
- **Prompt:** none (automatic, humans only). "RVM is specifically designed for robust human video matting…
  uses a recurrent [architecture]" ([README](https://github.com/PeterL1n/RobustVideoMatting#readme)) → temporal
  consistency built in. PLAYBOOK §4.7: "poor on objects or animals".
- **Speed:** HD 172 fps (RTX 3090, FP16), 134 fps (RTX 2060 Super, FP16), 104 fps (GTX 1080 Ti, FP32), with
  `downsample_ratio=0.25` ([README "Speed"](https://github.com/PeterL1n/RobustVideoMatting#speed)). CPU: ONNX
  models "Tested on ONNX Runtime with CPU and CUDA backends" (same README); measured here ~7.7 fps at 648×376
  ([PLAYBOOK §4.7](../../PLAYBOOK.md)).
- **Weights:** `rvm_mobilenetv3_fp32.onnx`, `rvm_resnet50_fp32.onnx` (+ fp16, TorchScript, TF, CoreML) on
  GitHub releases — reachable from the laptop.
- **Command (this repo):** `python scripts/matte.py in.mp4 --alpha-mov speaker.mov --matte matte.mp4`
  (ProRes 4444 `yuva444p10le` + original audio; see [`scripts/matte.py`](../../scripts/matte.py)).
- **Windows:** `scripts/matte.py` needs only numpy + onnxruntime + ffmpeg (derived: nothing OS-specific);
  the venv path is `vendor\.venvs\rea-video\Scripts\python.exe` on Windows, not `bin/python`.

### SAM 2 / SAM 2.1 — point/box/mask-prompted tracking of any object
- **Repo:** https://github.com/facebookresearch/sam2 · HEAD `2b90b9f5ceec907a1c18123530e92e794ad901a4` · last
  commit 2024-12-16 (repo last pushed 2026-05-30).
- **Licence:** "The SAM 2 model checkpoints, SAM 2 demo code … and SAM 2 training code are licensed under
  Apache 2.0" ([README "License"](https://github.com/facebookresearch/sam2#license)). Commercial use OK.
- **Prompt:** points, boxes, masks; video predictor "add prompts and propagate masklets throughout a video"
  ([README](https://github.com/facebookresearch/sam2#video-prediction)); API
  `add_new_points_or_box(inference_state, frame_idx, obj_id, points=None, labels=None, …, box=None)` and
  `add_new_mask` ([`sam2_video_predictor.py`](https://github.com/facebookresearch/sam2/blob/main/sam2/sam2_video_predictor.py)).
  Memory-based tracker → temporally consistent. Output is a **segmentation mask** (logits), not an alpha
  matte; MatAnyone's README names SAM 2 as the way to get its input mask
  ([MatAnyone README](https://github.com/pq-yang/MatAnyone#-inference)).
- **Sizes / speed:** SAM 2.1 tiny 38.9 M params (91.2 fps), small 46 M (84.8), base+ 80.8 M (64.1),
  large 224.4 M (39.5) — "Speed measured on an A100" ([README table](https://github.com/facebookresearch/sam2#sam-21-checkpoints)).
  CPU: **not stated**. VRAM: **not stated**.
- **CPU:** `build_sam2_video_predictor(..., device="cuda")` takes a `device` argument
  ([`build_sam.py`](https://github.com/facebookresearch/sam2/blob/main/sam2/build_sam.py)); the official
  notebook picks `cuda` → `mps` → `cpu` ([video notebook](https://github.com/facebookresearch/sam2/blob/main/notebooks/video_predictor_example.ipynb)).
  The CUDA extension is optional: "you can ignore it and still use SAM 2 (some post-processing functionality
  may be limited…)" (README), and `SAM2_BUILD_CUDA=0` turns its build off ([`setup.py`](https://github.com/facebookresearch/sam2/blob/main/setup.py)).
  RAM: `init_state` loads every frame as float32 at 1024×1024 ([`sam2/utils/misc.py`](https://github.com/facebookresearch/sam2/blob/main/sam2/utils/misc.py))
  → ~12.6 MB/frame, ~3.8 GB for 300 frames **(derived)**; trim or chunk long clips on the 15 GB container.
- **Input:** a JPEG folder (`00000.jpg`…) or an MP4; MP4 loading needs `decord` (misc.py), so use JPEGs.
- **Install:** Python ≥3.10, torch ≥2.5.1; `git clone https://github.com/facebookresearch/sam2 && cd sam2 && pip install -e .`
  (README). **Do not `pip install sam2`**: the PyPI package `sam2` 1.1.0 is uploaded by a third party
  (author "Jorge Insua", homepage `JinsuaFeito-dev/segment-anything-2`, [PyPI JSON](https://pypi.org/pypi/sam2/json));
  Meta's package is named `SAM-2` and is installed from the repo.
- **Weights:** `https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_{tiny,small,base_plus,large}.pt`
  (README) — reachable from the laptop. Also on the Hub (`facebook/sam2.1-hiera-*`) for the Transformers
  port `Sam2VideoModel` ([Transformers docs source](https://github.com/huggingface/transformers/blob/main/docs/source/en/model_doc/sam2_video.md)), cloud only.
- **Windows:** "If you are installing on Windows, it's strongly recommended to use WSL with Ubuntu" (README).
  Native Windows with `SAM2_BUILD_CUDA=0` is **unverified**.

### SAM 3 / SAM 3.1 — text-prompted detect + segment + track
- **Repo:** https://github.com/facebookresearch/sam3 · HEAD `8a0d491a3db545df8ef4a72893a01dbb5de8a33d` · last
  commit 2026-12-18 (active). SAM 3.1 "Object Multiplex" released 2026-03-27, "~7x speedup at 128 objects on a
  single H100" ([RELEASE_SAM3p1.md](https://github.com/facebookresearch/sam3/blob/main/RELEASE_SAM3p1.md)).
- **What it does:** "detect, segment, and track objects using text or visual prompts such as points, boxes, and
  masks… exhaustively segment all instances of an open-vocabulary concept specified by a short text phrase"
  ([README](https://github.com/facebookresearch/sam3#readme)). "It has 848M parameters" (README).
- **Licence:** "SAM License" ([LICENSE](https://github.com/facebookresearch/sam3/blob/main/LICENSE)): a
  "non-exclusive, worldwide, non-transferable and royalty-free limited license … to use, reproduce,
  distribute … and make modifications"; no non-commercial clause; forbids ITAR / military / weapons /
  sanctioned uses; redistribution must carry the licence. Covers code **and** weights.
- **Access:** "please request access to the checkpoints on the SAM 3 Hugging Face repo … you need to be
  authenticated" (README) → gated, **Hub-only → cloud only** (Hub blocked on the laptop).
- **Requirements (reference repo):** "Python 3.12 or higher, PyTorch 2.7 or higher, CUDA-compatible GPU with
  CUDA 12.6 or higher" (README). Install: `pip install torch==2.10.0 torchvision --index-url https://download.pytorch.org/whl/cu128`,
  `git clone https://github.com/facebookresearch/sam3 && cd sam3 && pip install -e .`.
- **Transformers port** (contributed 2025-11-19): `Sam3VideoModel` + `Sam3VideoProcessor` take a text prompt
  (`processor.add_text_prompt(inference_session, text="person")`) and `model.propagate_in_video_iterator(...)`
  returns per-frame `masks`, `boxes`, `object_ids` ([sam3_video.md](https://github.com/huggingface/transformers/blob/main/docs/source/en/model_doc/sam3_video.md));
  `Sam3TrackerVideoModel` is "an updated version of SAM2 Video that maintains the same API" for point/box prompts
  ([sam3_tracker_video.md](https://github.com/huggingface/transformers/blob/main/docs/source/en/model_doc/sam3_tracker_video.md)).
  The docs pass `processing_device="cpu"` / `video_storage_device="cpu"`, but **CPU inference speed is not
  stated anywhere**; with 848 M params, expect it to be the slowest option here **(derived)**.
- **Video minimal (Transformers, cloud):** see §(c) step 2a.

### Grounded-SAM-2 — text → box (Grounding DINO / Florence-2 / DINO-X) → SAM 2 tracking
- **Repo:** https://github.com/IDEA-Research/Grounded-SAM-2 · HEAD `b7a9c29f196edff0eb54dbe14588d7ae5e3dde28` ·
  last commit 2025-11-11. Licence: Apache-2.0 (GitHub API). Grounding DINO: https://github.com/IDEA-Research/GroundingDINO
  (Apache-2.0, HEAD `856dde20aee659246248e20734ef9ba5214f5e44`, last push 2024-08-12).
- **Prompt:** text; scripts `grounded_sam2_tracking_demo.py`, custom-video variants
  ([README](https://github.com/IDEA-Research/Grounded-SAM-2#readme)). Grounding DINO 1.5/1.6 and DINO-X are a
  **cloud API** needing a token from deepdataspace (README) — not local.
- **Install caveat:** the local Grounding DINO "need[s] the CUDA compilation environment to compile the
  `Deformable Attention` operator" (README). The alternative is Grounding DINO through Transformers
  (`IDEA-Research/grounding-dino-tiny`, `AutoModelForZeroShotObjectDetection`,
  [grounding-dino.md](https://github.com/huggingface/transformers/blob/main/docs/source/en/model_doc/grounding-dino.md)) — Hub, so cloud only.
- **Verdict (derived):** for text prompts, SAM 3 now does detection + tracking in one model; Grounded-SAM-2
  is the fallback when SAM 3 access is not granted.

### MatAnyone / MatAnyone 2 — mask-guided video matting (hair-quality alpha)
- **Repos:** https://github.com/pq-yang/MatAnyone · HEAD `e5ddc534c1fff9bb9e54cf476095d29071b7cb4f` · last
  commit 2026-03-04; https://github.com/pq-yang/MatAnyone2 ("Scaling Video Matting via a Learned Quality
  Evaluator") · HEAD `0079197acd6d16a741f71558809c06c586c579e0` · last commit 2026-07-28.
- **Licence:** NTU S-Lab License 1.0: "Redistribution and use for **non-commercial purpose** …"
  ([MatAnyone LICENSE](https://github.com/pq-yang/MatAnyone/blob/main/LICENSE),
  [MatAnyone2 LICENSE.txt](https://github.com/pq-yang/MatAnyone2/blob/main/LICENSE.txt)). **Not for commercial work.**
- **Prompt:** "we take a video and its first-frame segmentation mask as input. The segmentation mask could be
  obtained from interactive segmentation models such as SAM2" (README). MatAnyone's subtitle is "Stable Video
  Matting with Consistent Memory Propagation" → temporal. Multiple targets = one mask file per run.
- **CPU:** device helper returns `cuda` → `mps` → `cpu`
  ([`matanyone/utils/device.py`](https://github.com/pq-yang/MatAnyone/blob/main/matanyone/utils/device.py)),
  so it runs on CPU; speed and VRAM **not stated**. `--max-size N` downsamples when min(w,h) > N (README).
- **Weights:** `matanyone.pth` 141.4 MB and `matanyone2.pth` 141.4 MB on GitHub releases (auto-downloaded on
  first run, README) — reachable from the laptop. The Python `from_pretrained` route uses the Hub (cloud only).
- **Install / run (MatAnyone 2):** `pip install git+https://github.com/pq-yang/MatAnyone2` (README shows the
  `uv add matanyone2@git+…` form; not on PyPI — `pip index versions matanyone2` finds nothing), then
  `matanyone2 -i in.mp4 -m mask0.png` → `results/` with "the foreground output video and the alpha output video"
  (README). Windows: not stated.

### Cutie (and XMem) — mask propagation (video object segmentation)
- **Repo:** https://github.com/hkchengrex/Cutie · HEAD `ec5cdd4cf16f75c73ad785a2f96fb97dbad4125a` · last commit
  2024-11-08. Licence MIT (the GUI's bundled RITM code "follows RITM's license", README).
- **Prompt:** a first-frame **mask** (scripting API `processor.step(image, mask, objects=...)`), or clicks in the
  Qt GUI ([README](https://github.com/hkchengrex/Cutie#readme)). "a follow-up work of XMem with better
  consistency, robustness, and speed". Masks only, no alpha matting.
- **Platform:** "Tested on Ubuntu only"; the scripting demo moves tensors with `.cuda()` (README) → CPU needs
  edits **(derived)**. Weights 115–140 MB on the v1.0 GitHub release (`cutie-base-mega.pth`, etc.).
- **XMem:** https://github.com/hkchengrex/XMem · HEAD `f3b841d50df058910bbf690229ddc15fb1aef7d6` · MIT · last
  commit 2024-11-15; its README points to Cutie as the newer project. Use Cutie instead.
- **Verdict (derived):** SAM 2.1 already propagates from a point/box, so Cutie only earns its place when SAM 2
  drifts on a long or heavily occluded clip.

### EfficientTAM — lightweight SAM 2-style tracker
- https://github.com/yformer/EfficientTAM · HEAD `abcd061ebd3cc6e7527d152d75b890126aaa53f6` · last commit
  2025-01-06 · Apache-2.0 for "checkpoints and codebase" ([README](https://github.com/yformer/EfficientTAM#license)).
  Same predictor API shape (`build_efficienttam_video_predictor`). Checkpoints are on the Hub only → cloud
  only. CPU speed not stated.

### BiRefNet / BiRefNet-V2 — high-resolution per-image segmentation (stills; per-frame video)
- **BiRefNet:** https://github.com/ZhengPeng7/BiRefNet · HEAD `0dcc78392cd6f4b4f67d0d144a8459e1e2060223` · last
  commit 2026-12-15 · MIT. README: "**yes, the released weights may be used commercially**, provided you
  comply with the MIT License" (author's own assessment, "not legal advice")
  ([README](https://github.com/ZhengPeng7/BiRefNet#commercial-use-of-the-released-weights)).
  ONNX files of all weights on the [v1 GitHub release](https://github.com/ZhengPeng7/BiRefNet/releases/tag/v1);
  FP16 at 1024² "17 FPS … 3.45GB GPU memory on a single RTX 4090"; variants include `BiRefNet_HR`,
  `BiRefNet_HR-matting`, `BiRefNet-matting`, `BiRefNet_dynamic`, `BiRefNet_lite-2K` (Hub) and a video
  inference notebook (README news).
- **BiRefNet-V2:** https://github.com/ZhengPeng7/BiRefNet-V2 · HEAD `fe4a684e7fbc2b2740115b5139728d1e6d1364d2` ·
  last commit 2026-12-19 · MIT **plus Meta's DINOv3 License** for the weights (README). Only the paper's
  benchmark (DIS, COD, HRSOD) weights are out; general-use weights are not yet trained ("We need more GPU
  resources to train BiRefNet-V2 for general practical use", README). Hub/ONNX — cloud only. Not yet the
  pick for production cutouts **(derived)**.
- **Prompt:** none (salient object); BiRefNet also has a "Box Guided Segmentation" Colab (README badge).
  No temporal model → per-frame flicker on video **(derived)**.

### rembg — the still-image CLI (and frame-stream mode)
- https://github.com/danielgatis/rembg · HEAD `cf67529c55045e4ba46667b3d679df81fd900366` · last commit
  2026-12-18 · MIT · PyPI `rembg` 2.0.94 (2026-12-18), `requires_python <4.0,>=3.12`
  ([PyPI](https://pypi.org/pypi/rembg/json)).
- **Install:** `pip install "rembg[cpu,cli]"` or `"rembg[gpu,cli]"` (README).
- **Models** (downloaded on first use from GitHub releases, README): `u2net`, `u2netp`, `u2net_human_seg`,
  `isnet-general-use`, `sam` (point/box prompts), `birefnet-general`, `-lite`, `-portrait`, `-dis`, `-hrsod`,
  `-massive`, `birefnet-dynamic`, `ben3` (~434 MB; DINOv3 licence also applies), and **`bria-rmbg` — "The
  default" (~1.02 GB) — "RMBG-2.0 is released under a BRIA license that requires a paid agreement for
  commercial use"** (README "Models").
- **Edges:** `-dc` colour decontamination (cheap), `-a` closed-form alpha matting (slow), `-vm` ViTMatte
  (~110 MB extra, slower); "For portraits specifically, `birefnet-portrait` with `-dc` is a good starting
  point" (README "Choosing an edge mode").
- **Point prompt:** `rembg i -m sam -x '{ "sam_prompt": [{"type": "point", "data": [724, 740], "label": 1}] }' in.jpg out.png` (README).
- **Video:** `ffmpeg -i in.mp4 -an -f rawvideo -pix_fmt rgb24 pipe:1 | rembg b 1080 1920 -o frames/%05u.png`
  writes RGBA PNGs per frame (README `rembg b`); no temporal model.

### transparent-background (InSPyReNet)
- https://github.com/plemeri/transparent-background · HEAD `6860e05c4c57db8e29127aa78323b77c31b1188b` · last
  commit 2026-07-08 · MIT · PyPI 1.3.4 (2025-05-14).
- **CLI:** `transparent-background --source in.mp4 --type map` (video: "`rgba` … will not work for video";
  use `map` (greyscale matte) or `green`), `--mode base|fast|base-nightly`, `--resize static|dynamic`
  ([README](https://github.com/plemeri/transparent-background#pencil2-usage)). Stills: `--type rgba`.
- **Windows:** explicit "Install CPU version only — On Windows" steps (README). Weights `ckpt_base.pth` etc.
  on GitHub release 1.2.12 ([config.yaml](https://github.com/plemeri/transparent-background/blob/main/transparent_background/config.yaml)).
  Per-frame, no temporal model. CPU speed not stated.

### backgroundremover
- https://github.com/nadermx/backgroundremover · HEAD `fa480627829759b902f8c233388d7aa67ab38099` · last commit
  2026-07-10 · MIT · PyPI 0.4.5. Models: `u2net`, `u2netp`, `u2net_human_seg` (U-2-Net is Apache-2.0,
  https://github.com/xuebinqin/U-2-Net).
- **Video CLI:** `backgroundremover -i in.mp4 -tv -o out.mov` (ProRes 4444 `yuva444p10le`),
  `--alpha-codec libvpx-vp9 -o out.webm`, `-mk -o matte.mp4`; Windows: `python.exe -m backgroundremover.cmd.cli …`
  ([README](https://github.com/nadermx/backgroundremover#video)). GPU "typically 5-10x faster than CPU".
  Per-frame u2net → same quality class as `hyperframes remove-background` **(derived)**.

### BEN2 / BEN3 (Prama LLC)
- BEN2: https://github.com/PramaLLC/BEN2 · HEAD `2c99a5da477b5523585bfa5c893888a6e818a8f6` · last commit
  2026-01-02 · MIT; "Our Base model is open source"; `model.segment_video(..., webm=True)` for alpha video;
  weights on the Hub only ([README](https://github.com/PramaLLC/BEN2#readme)).
- BEN3: https://github.com/PramaLLC/BEN3 · HEAD `4187bdda0c63b1d294a1d695f226b1ef683c4c8f` · last commit
  2026-12-10 · "MIT License, subject to applicable third-party licensing terms" (DINOv3 encoder); CLI
  `ben3 image input.jpg foreground.png --weights ben3.onnx --device cpu`; video → transparent WebM
  ([README](https://github.com/PramaLLC/BEN3#readme)). The "full commercial model" (fusion network) is
  proprietary. `rembg -m ben3` gets the open ONNX from GitHub (rembg README).

### MODNet and BackgroundMattingV2 (older people-matting baselines)
- MODNet: https://github.com/ZHKKKe/MODNet · HEAD `28165a451e4610c9d77cfdf925a94610bb2810fb` · last commit
  2022-07-29 · Apache-2.0 for "code, models, and demos" ([README](https://github.com/ZHKKKe/MODNet#license)).
  Trimap-free portrait matting, per-frame. Superseded in practice by RVM for video **(derived)**; Remotion's
  `@remotion/video-matting` uses it (`model: 'modnet'`).
- BackgroundMattingV2: https://github.com/PeterL1n/BackgroundMattingV2 · HEAD `a8e82df9f594578edf287dbb2b289ebcc50fbf00`
  · last commit 2023-12-22 · MIT. "requires capturing an additional background image" — only useful when a
  clean plate of the empty set was shot ([README](https://github.com/PeterL1n/BackgroundMattingV2#readme)).

### Not recommended for agents
- **Track-Anything** (https://github.com/gaomingqi/Track-Anything, MIT, HEAD `5e410c6…`, 2025-12-13) and the
  **Cutie / MatAnyone Gradio demos**: GUI-first.
- **Segment-and-Track-Anything** (https://github.com/z-x-yang/Segment-and-Track-Anything): **AGPL-3.0**.
- **DEVA** (https://github.com/hkchengrex/Tracking-Anything-with-DEVA): licence reported as `NOASSERTION` by
  GitHub; open-world auto-segmentation, more than these jobs need.
- **ProPainter** (https://github.com/sczhou/ProPainter): inpainting (clean plates), not rotoscoping; licence
  `NOASSERTION` on GitHub.

---

## (c) Recommended pipelines

Commands are bash. On Windows PowerShell, replace `\` line continuations with a backtick and
`vendor/.venvs/<name>/bin/python` with `vendor\.venvs\<name>\Scripts\python.exe`. `FPS` is the source frame
rate from `ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 in.mp4`.
None of the scripts below were run for this note; the API calls are copied from the cited sources.
**Always trim to the shot first** (a 2–3 s test before the full clip) and check hair, hands and edges on a
contact sheet, as PLAYBOOK §4.7 says.

### C1. Person cutout on CPU

1. **Default: RVM, already installed.**
   ```bash
   PY=vendor/.venvs/rea-video/bin/python
   $PY scripts/matte.py in.mp4 --alpha-mov speaker.mov --matte matte.mp4
   ```
   For text-behind-subject, stack: `in.mp4` → text → `speaker.mov`. For a WebM for HyperFrames/browsers:
   ```bash
   ffmpeg -i speaker.mov -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 -an speaker.webm
   ```
2. **If hair/edges or flicker are not good enough, and the job is non-commercial:** seed MatAnyone 2 with
   RVM's own first frame, thresholded to a hard mask.
   ```bash
   ffmpeg -i matte.mp4 -frames:v 1 -vf "format=gray,lut=y='if(gt(val,127),255,0)'" mask0.png
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
   pip install git+https://github.com/pq-yang/MatAnyone2
   matanyone2 -i in.mp4 -m mask0.png --max-size 720     # → results/: foreground + alpha videos
   ```
   Then merge its alpha with the source (C3). On the laptop drop `--max-size` and install the CUDA torch wheel.
3. **Quick per-frame option** when a WebM plus a hole-cut plate is wanted in a HyperFrames project:
   `npx hyperframes remove-background in.mp4 -o subject.webm --background-output plate.webm --quality best`
   (u2net_human_seg at 320×320, per frame; ~2 fps at 1080p on CPU per the hyperframes skill, §d).

### C2. Point- or text-prompted object cutout on CPU

1. **Frames:** `mkdir frames && ffmpeg -i in.mp4 -q:v 2 -start_number 0 frames/%05d.jpg` (the SAM 2 notebook's
   command). Keep clips short: ~12.6 MB RAM per frame at 1024² **(derived)**.
2. **Pick the object.**
   - **Point/box chosen by the agent (works everywhere):** look at `frames/00000.jpg` (overlay a grid with
     ffmpeg `drawgrid` if useful), pick one or more positive points on the object (and negative points on
     things to exclude), or a box `x0,y0,x1,y1` in source pixels.
   - **2a. Text prompt (cloud container only; needs accepted access to `facebook/sam3` and an HF token):**
     ```python
     # pip install transformers torch  (CPU)   — API from transformers docs/model_doc/sam3_video.md
     from transformers import Sam3VideoModel, Sam3VideoProcessor
     from transformers.video_utils import load_video
     model = Sam3VideoModel.from_pretrained("facebook/sam3")
     proc = Sam3VideoProcessor.from_pretrained("facebook/sam3")
     frames, _ = load_video("in.mp4")
     s = proc.init_video_session(video=frames, inference_device="cpu",
                                 processing_device="cpu", video_storage_device="cpu")
     s = proc.add_text_prompt(inference_session=s, text="red coffee mug")
     for out in model.propagate_in_video_iterator(inference_session=s):
         r = proc.postprocess_outputs(s, out)   # r["masks"], r["boxes"], r["object_ids"], r["scores"]
         ...  # save r["masks"] (union or the chosen object id) as masks/%05d.png
     ```
     CPU speed is unknown (848 M params): if it is too slow, run SAM 3 **only on frame 0** with
     `Sam3Model` (image) to get a box, then track with SAM 2.1 below. Fallback without SAM 3 access:
     Grounding DINO tiny via Transformers → box.
3. **Track with SAM 2.1 (CPU), write one mask PNG per frame.**
   ```bash
   git clone https://github.com/facebookresearch/sam2 vendor/sam2
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
   SAM2_BUILD_CUDA=0 pip install -e vendor/sam2
   curl -L -o vendor/models/sam2.1_hiera_small.pt \
     https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_small.pt
   ```
   ```python
   # track.py — API from the sam2 README and sam2_video_predictor.py
   import os, numpy as np, torch
   from PIL import Image
   from sam2.build_sam import build_sam2_video_predictor
   pred = build_sam2_video_predictor("configs/sam2.1/sam2.1_hiera_s.yaml",
                                     "vendor/models/sam2.1_hiera_small.pt", device="cpu")
   with torch.inference_mode():
       st = pred.init_state(video_path="frames")
       pred.add_new_points_or_box(st, frame_idx=0, obj_id=1,
                                  points=np.array([[540, 1100]], np.float32),   # x, y in source pixels
                                  labels=np.array([1], np.int32))               # 1 = include, 0 = exclude
       # or: box=np.array([x0, y0, x1, y1], np.float32)
       os.makedirs("masks", exist_ok=True)
       for f, ids, logits in pred.propagate_in_video(st):
           a = torch.sigmoid(logits[0, 0]).clamp(0, 1).numpy()                  # soft edge, not a true matte
           Image.fromarray((a * 255).astype(np.uint8)).save(f"masks/{f:05d}.png")
   ```
   Use `sam2.1_hiera_t.yaml` / `sam2.1_hiera_tiny.pt` if small is too slow; add more points on the frame
   where it drifts (`frame_idx=N`) and re-propagate. On the laptop GPU, `device="cuda"` and `hiera_b+`/`large`.
4. **Optional edge refinement:** non-commercial → `matanyone2 -i in.mp4 -m masks/00000.png` (thresholded) and
   use its alpha instead. Commercial → keep the SAM 2 soft masks and feather 1–2 px in C3
   (`gblur=sigma=1.5` on the alpha) **(derived)**.
5. **Encode** (C3).

### C3. Masks (PNG sequence or greyscale video) → alpha video

```bash
# ProRes 4444 with alpha + original audio (editor round-trip)
ffmpeg -i in.mp4 -framerate $FPS -i masks/%05d.png \
  -filter_complex "[1:v]format=gray[a];[0:v][a]alphamerge,format=yuva444p10le[v]" \
  -map "[v]" -map 0:a? -c:v prores_ks -profile:v 4444 -c:a copy -shortest cutout.mov

# VP9 WebM with alpha (HyperFrames / browsers)
ffmpeg -i in.mp4 -framerate $FPS -i masks/%05d.png \
  -filter_complex "[1:v]format=gray[a];[0:v][a]alphamerge[v]" \
  -map "[v]" -map 0:a? -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 -c:a libopus -shortest cutout.webm
```
For an alpha **video** (MatAnyone's alpha output, `matte.mp4`), replace `-framerate $FPS -i masks/%05d.png`
with `-i alpha.mp4`. Add `,gblur=sigma=1.5` after `format=gray` to feather a hard mask; add
`,scale=W:H` there if the masks were written at another size.

### C4. Still cutouts

```bash
pip install "rembg[cpu,cli]"                                   # Python ≥3.12
rembg i -m birefnet-general -dc product.jpg product.png        # objects, products, pets
rembg i -m birefnet-portrait -dc face.jpg face.png             # people
rembg i -m sam -x '{"sam_prompt":[{"type":"point","data":[724,740],"label":1}]}' in.jpg out.png
transparent-background --source in.jpg --type rgba             # second opinion (InSPyReNet)
```
Never rely on rembg's default model for commercial work (bria-rmbg, paid licence); always pass `-m`.

---

## (d) What is already in this repo

| Where | What it offers | Command |
|---|---|---|
| [`scripts/matte.py`](../../scripts/matte.py) + [PLAYBOOK §4.7](../../PLAYBOOK.md) | RVM, CPU ONNX, people only; ProRes 4444 alpha, green comp, greyscale matte; refuses to overwrite | `python scripts/matte.py in.mp4 --alpha-mov out.mov` (`--green`, `--matte`, `--model resnet50`, `--downsample`) |
| `media-use` skill: [`audio/references/remove-background.md`](../../.claude/skills/media-use/audio/references/remove-background.md), [`references/local.md`](../../.claude/skills/media-use/references/local.md) | `npx hyperframes remove-background`: `u2net_human_seg` (Apache-2.0); video → VP9 WebM alpha or ProRes 4444, image → PNG; `--background-output` hole-cut plate; `--quality fast/balanced/best` (VP9 CRF only); `--device cpu/cuda/coreml`. Upstream source: input resized to **320×320** per frame, weights from rembg's GitHub release (~168 MB), ~1.5 GB RAM ([hyperframes `background-removal/`](https://github.com/heygen-com/hyperframes/tree/main/packages/cli/src/background-removal)) | `npx hyperframes remove-background in.mp4 -o subject.webm [--background-output plate.webm]` |
| `media-use` [`references/heygen.md`](../../.claude/skills/media-use/references/heygen.md) | HeyGen cloud cutout of "a filmed person (or object)"; paid credits, HyperFrames sign-in | `npx hyperframes media-use generate --type cutout --video in.mp4 --out cutout.webm` |
| `media-use` [`references/media-treatment-recipes.md`](../../.claude/skills/media-use/references/media-treatment-recipes.md) ("Freeze-Frame Cutout") | still cutout of one extracted frame | `ffmpeg -ss T -i in.mp4 -frames:v 1 f.png` → `npx hyperframes remove-background f.png -o cut.png` |
| `hyperframes` [`references/captions.md`](../../.claude/skills/hyperframes/references/captions.md) | text-behind-speaker layering; says the matte model "drops mic arms, lets large rigs near the body leak in, and flickers on held objects… runs at about 2 fps at 1080p on CPU" | — |
| `hyperframes-cli` [`references/lint-validate-inspect.md`](../../.claude/skills/hyperframes-cli/references/lint-validate-inspect.md) | `check` measures each word against a transparent video's alpha (occlusion errors) | `npx hyperframes check` |
| `reverse-any-video` [`references/people.md`](../../.claude/skills/reverse-any-video/references/people.md) | uses the same remove-background for text behind a person | — |
| `remotion-markup` [`video-matting.md`](../../.claude/skills/remotion-markup/video-matting.md) | `@remotion/video-matting` `separateVideoLayers()`: `modnet` (people) or experimental `ben2-base` (general). "A compatible GPU is required" (ONNX Runtime WebGPU) per [remotion.dev/docs/video-matting/node](https://www.remotion.dev/docs/video-matting/node); models via Transformers.js (Hub → cloud only, and the cloud has no GPU) | Node API, not a CLI |
| `tesseract-*` skills ([`references/motion-design.md`](../../.claude/skills/tesseract-video/references/motion-design.md), [`references/capabilities.md`](../../.claude/skills/tesseract-video/references/capabilities.md), [`UPSTREAM-THIRD_PARTY_NOTICES.md`](../../.claude/skills/tesseract-video/UPSTREAM-THIRD_PARTY_NOTICES.md)) | `personMatte` effect (MediaPipe Selfie Segmentation + PP-HumanSegV2-Lite, Apache-2.0) and `depthMatte` (Depth Anything V2 Small), used as track mattes inside a `.tsrct` render; weights from the Captions CDN on first render. Exporting the matte as a standalone alpha file is not described in the skills | an effect in a Tesseract document |
| `raea` | no segmentation. `--alpha` renders its own graphics with transparency; `raea make splat train --matte none\|black` is for splat training ([`reference/cli.md`](../../.claude/skills/raea/reference/cli.md)) | — |
| `pixel-style` | no segmentation: a feathered rectangle "plate" behind the footage; `--overlay-only` writes its graphics as ProRes 4444 alpha ([`references/ffmpeg.md`](../../.claude/skills/pixel-style/references/ffmpeg.md)) | — |
| `openscreen-*` | none (screen-recording effects only) | — |
| `rea-video` | flags background replacement when analysing a video ([`references/taxonomy.md`](../../.claude/skills/rea-video/references/taxonomy.md)); its `code-remake` "cutout" is a Lab colour distance from a flat ground ([`rea_video/layers.py`](https://github.com/JuneYaooo/rea-video/blob/main/rea_video/layers.py)), not a subject matte | — |

Gap: nothing in the repo does **prompted, arbitrary-object** video cutouts; C2 (SAM 2.1 + ffmpeg) fills it.

---

## Appendix: repo heads checked on 2026-12-20

| Repo | HEAD | Last commit | Licence |
|---|---|---|---|
| PeterL1n/RobustVideoMatting | 53d74c6826735f01f4406b5ca9075eee27bec094 | 2023-03-13 | GPL-3.0 |
| facebookresearch/sam2 | 2b90b9f5ceec907a1c18123530e92e794ad901a4 | 2024-12-16 | Apache-2.0 |
| facebookresearch/sam3 | 8a0d491a3db545df8ef4a72893a01dbb5de8a33d | 2026-12-18 | SAM License |
| IDEA-Research/Grounded-SAM-2 | b7a9c29f196edff0eb54dbe14588d7ae5e3dde28 | 2025-11-11 | Apache-2.0 |
| IDEA-Research/GroundingDINO | 856dde20aee659246248e20734ef9ba5214f5e44 | (pushed 2024-08-12) | Apache-2.0 |
| pq-yang/MatAnyone | e5ddc534c1fff9bb9e54cf476095d29071b7cb4f | 2026-03-04 | S-Lab 1.0 (non-commercial) |
| pq-yang/MatAnyone2 | 0079197acd6d16a741f71558809c06c586c579e0 | 2026-07-28 | S-Lab 1.0 (non-commercial) |
| hkchengrex/Cutie | ec5cdd4cf16f75c73ad785a2f96fb97dbad4125a | 2024-11-08 | MIT |
| hkchengrex/XMem | f3b841d50df058910bbf690229ddc15fb1aef7d6 | 2024-11-15 | MIT |
| yformer/EfficientTAM | abcd061ebd3cc6e7527d152d75b890126aaa53f6 | 2025-01-06 | Apache-2.0 |
| ZhengPeng7/BiRefNet | 0dcc78392cd6f4b4f67d0d144a8459e1e2060223 | 2026-12-15 | MIT |
| ZhengPeng7/BiRefNet-V2 | fe4a684e7fbc2b2740115b5139728d1e6d1364d2 | 2026-12-19 | MIT (+ DINOv3) |
| danielgatis/rembg | cf67529c55045e4ba46667b3d679df81fd900366 | 2026-12-18 | MIT (per-model licences) |
| plemeri/transparent-background | 6860e05c4c57db8e29127aa78323b77c31b1188b | 2026-07-08 | MIT |
| nadermx/backgroundremover | fa480627829759b902f8c233388d7aa67ab38099 | 2026-07-10 | MIT |
| PramaLLC/BEN2 | 2c99a5da477b5523585bfa5c893888a6e818a8f6 | 2026-01-02 | MIT |
| PramaLLC/BEN3 | 4187bdda0c63b1d294a1d695f226b1ef683c4c8f | 2026-12-10 | MIT (+ DINOv3), per README |
| ZHKKKe/MODNet | 28165a451e4610c9d77cfdf925a94610bb2810fb | 2022-07-29 | Apache-2.0 |
| PeterL1n/BackgroundMattingV2 | a8e82df9f594578edf287dbb2b289ebcc50fbf00 | 2023-12-22 | MIT |
