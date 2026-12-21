# Tracking: planar labels and pose-driven muscle highlights

**Short answer:**
- **Planar tracking (Jeff cards #7, #10, #11, #16):** **can do.** A 300-line OpenCV script tracks a 4-corner
  plane, writes per-frame homographies, and corner-pins a TOB label with motion blur and occlusion. Error
  against an independent check stayed under 1 px on most frames: SIFT agreement p95 ≤ 0.6 px, or a
  rectified-plane residual ≤ 0.5 px where SIFT had too few matches. This held on slider pans, a gimbal dolly
  and a whip-pan landing. It needs a human to pick 4 corners on one frame. It does not do 3D camera solves.
- **On-body muscle highlight:** **can do with work, on front-facing and 3/4 upright shots only.** MediaPipe Pose
  places quads, biceps, front delts and pecs believably on upright front and 3/4 demonstrations. Lats work
  from the front as side wings. Back close-ups, inverted bodies (dragon flag) and close-ups without legs
  **fail**, and MediaPipe's own visibility score **does not flag them** (it stays at 0.9–1.0 on clearly wrong
  skeletons). A geometric plausibility gate plus a user-approved still is required. Without them, "wrong
  muscle" errors will reach a reel. It looks like a soft red glow on the muscle, not like Jeff's
  skin-blended striated anatomy art.

All tests used Jeff Nippard footage, **internal only**. Every render is outside the repo in
`C:\Users\p001067m\video-research\mg-spikes\tracking\`. Spike code lives in the same folder; nothing in the
repo was changed except this file.

---

## 1. What I tried

### Environment
```powershell
py -3.12 -m venv vendor\.venvs\track
vendor\.venvs\track\Scripts\python.exe -m pip install opencv-python mediapipe numpy pillow
# -> opencv-python 5.1.0.95, opencv-contrib-python 5.1.0.95 (pulled by mediapipe), mediapipe 1.5.0,
#    numpy 2.5.5, pillow 13.0.0, matplotlib 3.11.2 (mediapipe dep)
Invoke-WebRequest https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task  # 9.4 MB
Invoke-WebRequest https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task # 30.7 MB
```
Every download worked: PyPI and Google storage are reachable, and nothing was blocked.

### Spike files (`...\mg-spikes\tracking\`)
| File | What it does |
|---|---|
| `planar_track.py` | Planar tracker, corner-pin label render, ProRes 4444 alpha overlay, verification. |
| `rectify_check.py` | Rectifies frames back into the keyframe and measures the phase-correlation residual. This is the drift check where SIFT can't run. |
| `gridframe.py`, `sheet.py` | Corner-picking grid stills and contact sheets. |
| `run_planar.ps1` | All 6 planar runs × 2 modes. |
| `pose_extract.py` | MediaPipe Pose Landmarker in VIDEO mode, 2 poses, keeps the largest; optional MediaPipe person mask. |
| `muscles.py` | Muscle regions from landmarks, smoothing, gating, matte clipping, TOB-red render. |
| `run_pose.ps1`, `run_mattes.ps1`, `run_muscles.ps1` | Batch runs. |
| `plots.py`, `plausibility.py` | Confidence plots, jitter plots and the failure detector. |
| `label_ar.html` + `fonts/` | A Chrome-rendered Bebas + Cairo 900 Arabic label, warped by the tracker. |

---

## A. Planar tracking

### Method (`planar_track.py`)
The input is a clip range, a keyframe time, and 4 corners on that keyframe (full-res px). An optional label
quad sets where the label sits on the plane. Tracking runs at **0.5× scale**, forward and backward from the
keyframe.

1. **Predict.** Pyramidal KLT (21 px window, 4 levels) on corners inside the projected region, with a
   forward-backward check under 1 px. Each point keeps its keyframe coordinate, so RANSAC gives
   *keyframe → frame* directly instead of chaining frame-to-frame matrices.
   - **Fallback:** if KLT has fewer than 12 inliers (whip pan, blur), SIFT matching against the keyframe.
   - **Last resort:** hold the previous pose.
2. **Refine ("full" mode).** Rectify the frame into keyframe coordinates and run `findTransformECC`
   (homography, 60 iterations) against the keyframe patch. ECC is masked to the region, the valid area and
   the inverse of a person matte. It is rejected if `cc < 0.4` or if it moves the corners by more than
   25 px. Accepted refinements re-anchor every frame to the keyframe, so error doesn't accumulate.
3. **Re-seed.** Snap the KLT points to the refined H only when ECC was accepted. Re-seeding from an
   un-refined prediction re-introduces drift: on the wall test, the max residual went from 0.31 px to
   2.03 px.
4. **Confidence gate.** Hide the label (3-frame ramp) on frames that are `hold`, or that have fewer than
   60 KLT inliers without ECC. On the whip-pan test this stopped the label appearing in the previous shot of
   Jeff's pillar splice.
5. **Render.**
   - **Label:** a Bebas Neue "PULL-UP BAR" in chalk over a Triple Red rule with a soft onyx shadow. Any RGBA
     PNG also works (`--label-png`).
   - **Warp:** corner-pinned per frame into a region of interest only.
   - **Motion blur:** shutter-angle blur (180°, adaptive samples at ~1.5 px spacing).
   - **Occlusion:** optional, `label × (1 − person matte)`.
   - **Outputs:** `_comp.mp4` (preview over the footage), `_overlay.mov` (ProRes 4444 with alpha,
     `yuva444p12le` verified), `_track.json` (per-frame 3×3 homographies, label corners, per-frame source
     and inliers/cc), and stills.

Mode `klt` skips step 2, to compare drift.

**Drift measurement:**
- **`--verify`:** an independent SIFT keyframe→frame homography per frame (at least 25 inliers). It reports
  the max disagreement over a 5×3 grid of label points that are on screen.
- **`rectify_check.py`:** where SIFT fails (dark carpet), it rectifies each frame with the tracked H and
  phase-correlates it against the keyframe inside the region. That gives the residual shift in px, plus a
  visual strip where the floor logos must stand still.

Command (one example; all runs are in `run_planar.ps1`):
```powershell
$py="...\vendor\.venvs\track\Scripts\python.exe"
& $py planar_track.py "$v\RubpsN9VHM4.mp4" --start 22.9 --end 26.36 --key 24.6 `
   --region "0,1180,1080,1180,1080,1900,0,1900" --label-quad "160,1420,920,1420,980,1720,100,1720" `
   --verify --mode full --out out\k_lunch_full
& $py rectify_check.py clips\g_lobby.mp4 0 out\g_lobby_full 0 1530 1080 1920 0 60 120 199
```

### Results (1080×1920, 30 fps; tracking at 0.5× scale)

| Clip (card) | Shot | Frames | Mode | Track ms/f | Independent error (px) | Gated frames | Render ms/f |
|---|---|---|---|---|---|---|---|
| `k_lunch` (#7) 22.9–26.36 s | Lateral slider pan over granite counter, 27 px/frame | 104 | full | 97 | SIFT median 0.16 / p95 0.61 / max 0.73 | 0 | 65 |
| | | | klt | 8.5 | SIFT 0.14 / 0.59 / 0.84 | 0 | 104* |
| `k_bfast` (#7) 12.83–16.46 s | Slider pan; region starts off-screen | 109 | full | 115 | SIFT 0.17 / 1.73 / 3.51 | 8 | 66 |
| | | | klt | 14.5 | SIFT 0.16 / 0.52 / 0.78 | 17 | 46 |
| `g_lobby` floor (#10) 5.17–11.87 s | Gimbal push-in and pan, Jeff walking, dark carpet with logos | 200 | full | 39 | rectified residual median 0.29 / p95 0.38 / max 0.51 (SIFT: no matches) | 0 | 49 |
| | | | klt | 8.3 | rectified 0.35 / 0.53 / 0.80 | 0 | 50 |
| `g_wall` (#10), same shot | Textured wall with protruding plates; Jeff in front (matte-excluded) | 200 | full | 109 | rectified 0.21 / 0.29 / 0.31 (SIFT 4.7 median, biased by non-planar plates) | 0 | 48 |
| | | | klt | 6.8 | rectified 0.39 / 0.57 / 0.64 | 0 | 44 |
| `g_row` (#10) 29.8–31.76 s | Slow dolly-in over carpet | 59 | full | 40 | SIFT 0.11 / 0.18 / 0.19 | 0 | 55 |
| | | | klt | 12 | SIFT 0.22 / 0.38 / 0.50 | 0 | 145* |
| `g_cable` (#10) 38.95–40.46 s | Jeff's pillar splice + decelerating whip pan | 46 | full | 234 | SIFT 0.11 / 0.38 / 0.58 (34 frames) | 7 (blur/splice) | 127 |
| | | | klt | 51 | SIFT 0.24 / 0.54 / 0.55 | 7 | 116 |

\* Render times swing by about 2× between runs because the laptop was shared with other jobs. Typical render
is 45–65 ms per frame, including the x264 preview and the ProRes 4444 encode. Decode with ffmpeg is about
20–40 ms per frame.

**Scale:** on `k_lunch`, 0.25× tracks at 22 ms per frame with a max error of 2.1 px, against 0.5× at about
75–97 ms per frame with a max of 0.73 px. Use 1.0× only with a fresh verify: the SIFT verify itself gave
outliers at full resolution.

**Drift without the keyframe refine:** even pure KLT stayed under 1 px on these 2–7 s shots, because every
point keeps its keyframe coordinate (no chained matrices). ECC re-anchoring mainly helps:
- on the longer shots (wall: 0.64 → 0.31 px max);
- on smoothness (`g_row` corner acceleration 0.13 → 0.03 px/frame²).

It made things slightly worse on `k_bfast` (3.5 px vs 0.8 px max). There, ECC locked onto Jeff's burnt-in
price tags and the non-planar bowls as their motion blur differed from the keyframe.

**Stills I looked at:**
- `out\k_lunch_full_sheet.jpg`: the label sits flat on the counter through the pan, in the right perspective.
  `out\k_lunch_crop51b.png` shows the motion blur matching the granite smear.
- `out\g_row_full_sheet.jpg`: the floor label grows correctly as the camera dollies in.
- `out\g_cable_full_sheet.jpg` and `out\g_cable_full_first12.jpg`: hidden during the splice, then it enters
  with the new plate, blurred during the whip.
- `out\g_wall_full_sheet.jpg`: the wall label stays locked while the camera pushes in about 1.4×.
- `out\g_lobby_full_rectified.jpg`: the floor logos are stationary across f0, f60, f120 and f199.
- `out\k_lunch_ar_crop.jpg`: the Chrome-rendered "PULL-UP BAR / عقلة" (Bebas + Cairo 900), correctly shaped
  and warped onto the counter.

### Verdict per Jeff element (planar)

| Jeff element | Verdict | Evidence / limit |
|---|---|---|
| World-tracked price/weight tags on a counter during a slider pan (#7, Shots #11, #17, #34) | **Can do** | `k_lunch`, `k_bfast`: under 1 px against SIFT. Tags enter and leave frame naturally. |
| Perspective machine callouts on floor or wall in 1–2 s gimbal shots (#10, 24 callouts) | **Can do** | `g_row`, `g_lobby`, `g_wall`: under 0.6 px. |
| Callout landing out of a whip pan (#10, 39.1–40.4 s) | **Can do with work** | `g_cable`: good once the plate settles. Frames inside the blur are gated off; Jeff's label is likewise unreadable there. |
| Label behind a foreground object or person (#10 Shot #27 uprights, #11 titles behind lifter) | **Can do with work** | `--matte` multiplies by `1 − matte` (tested with the RVM person matte on `g_lobby`). Non-person occluders such as machine uprights need a SAM mask from `scripts/roto.py`. |
| Bench-pad "WARNING" sign (#11), PubMed wall board (#16) | **Can do** | The same corner-pin. Any RGBA graphic works via `--label-png`. |
| Glowing 3D wireframes hugging machines with parallax (#10 Muscle Lab) | **Can't** | They need a 3D camera solve and models, not a plane. Out of scope for this tool. |

---

## B. Pose-driven muscle highlight

### Method (`pose_extract.py` + `muscles.py`)
1. **Pose.** MediaPipe Pose Landmarker (Tasks API, VIDEO mode, `num_poses=2`, keep the largest), with full and
   heavy models compared. It saves 33 landmarks (px, z, visibility, presence) and, optionally, MediaPipe's own
   person mask.
2. **Gap fill and smoothing.** Linear fill of gaps up to 6 frames. Three filters compared:
   - **raw**;
   - **One Euro** (causal; min cutoff 1.2 Hz, beta 0.02);
   - **zero-phase**: a confidence-weighted Gaussian, σ = 1.5 frames, run forward and backward. That is
     possible because we render offline.
3. **Regions** are built from landmarks in a torso frame. The origin is the shoulder midpoint. "Down" is the
   hip midpoint. "Across" blends the half-shoulder vector into the half-hip vector. So regions follow tilt,
   bend-over and twist. Body scale is `B = max(shoulder width, 0.45 × torso length)`.

   | Muscle | Region |
   |---|---|
   | Pecs | 8-point (u, v) polygon per side, from the shoulder line down to v = 0.38. |
   | Lats | Front view: a wing under the armpit at u ≈ 0.75–0.97, v = 0.17–0.66. Back view: a big V polygon. |
   | Front delts | Ellipse at shoulder + 16 % of the upper arm, nudged inward. |
   | Biceps | Tapered teardrop from 28–93 % of the shoulder→elbow segment. Side views shift it 45 % toward the chest side (nose vs ear direction) and narrow it. |
   | Quads | Tapered teardrop from 6–95 % of hip→knee, width 0.21 B. |
   - **Arms in front of the torso:** they are subtracted from pecs and lats.
   - **Facing:** `(x_Lsh − x_Rsh) / B` gates which muscles may show: pecs only when facing > 0.12, delts
     when facing > −0.1, and so on. It can be overridden with `--view front|back|side`.
4. **Gating.** Each side of each muscle fades between landmark visibility 0.5 and 0.75. Limb muscles use only
   their own side's landmarks. A first version also required the knees for upper-body muscles, which wiped
   out highlights whenever the legs were hidden.
5. **Matte clipping.** RVM via `scripts/matte.py` in the roto venv, at 0.12–0.21 s per frame on CPU, or
   MediaPipe's person mask (`--matte mpseg`). At the muscle level they looked the same on the test frame
   (`mus\b_rev_matte_compare.jpg`), because muscle regions sit well inside the body. The matte matters
   most for the glow and for limb edges.
6. **Look.** The default is **"tint"**: an HSV colour blend with TOB red hue, saturation 0.9 and the skin's
   own value (shading), at 0.85 opacity, plus a soft **screen glow** (σ = 0.12 B) kept near the body.
   - A first Lab-based tint clipped out of gamut on light clothing and turned orange. HSV keeps it Triple Red.
   - **"Multiply"** is subtler (`mus\b_rev_mult_f035.jpg`).
   - The design spec's "multiply, no glow" look is `--mode multiply --glow 0`.
   - The renderer also writes a grey muscle matte (`_musclematte.mp4`), so the final compositor can apply
     the blend itself.

Commands:
```powershell
powershell -File run_pose.ps1 full heavy     # 10 clips x 2 models
powershell -File run_mattes.ps1              # RVM mattes via repo scripts/matte.py (roto venv)
powershell -File run_muscles.ps1             # renders + metrics + debug stills
& $py plots.py; & $py plausibility.py
```

### Test clips
| Name | Source (card), time | Shot | Muscles |
|---|---|---|---|
| `q_intro` | A9OxBT-6Mw0 (#21) 0–2.9 s | Seated front, shorts. **Jeff's own quad glow** is burnt in from f34. | quads |
| `q_split` | A9Ox 9.85–14.2 s | Bulgarian split squat, front, T-shirt | all 5 |
| `q_squat` | A9Ox 47.4–49.9 s | Face close-up → pull-back → deep squat | quads |
| `b_rev` | qOe5uDVSqnE (#9) 34.52–36.9 s | Reverse curls, standing 3/4 | biceps, delts, pecs |
| `b_side` | qOe5 39.05–41.6 s | Pure side-profile curl (Jeff's forearm overlay burnt in) | biceps, delts |
| `l_back` | 1mGXae-LCiM (#3) 10.92–15.75 s | Shirtless rear close-up, no legs or face (Jeff's anatomy overlay burnt in) | lats |
| `r_front` | 1mGX 33.5–38 s | Bent-over row from the front, legs hidden by the plate | lats, delts, biceps |
| `r_side` | 1mGX 2–6.25 s | Two people at first, then a T-bar row front-3/4 | biceps, lats, delts |
| `inv_side` | eLCBC6fjtQU (#11) 4.12–5.35 s | Dragon flag, side, **inverted** | quads, pecs, lats |
| `inv_top` | eLCBC 42–45 s | Dragon flag from overhead (body rotated 90°) | quads, pecs, lats |

### Results

**Speed (CPU only; the MediaPipe Python GPU delegate isn't available on Windows):**
- **Pose:** full model 80–100 ms per frame, heavy 110–140 ms per frame at 1080×1920 input.
- **Muscle render:** 100–165 ms per frame (masks at half-res, blend in an ROI).
- **RVM matte:** 0.12–0.21 s per frame.
- **Total:** about 0.35–0.5 s per frame, so a 5 s demo takes about 1 minute.

**Detection and confidence** (`mus\confidence_over_time.png`, `pose\*_pose.json`):
| Clip | Full: detected | Heavy: detected | Median confidence of the gated muscles | Notes |
|---|---|---|---|---|
| q_intro, q_split, b_rev, r_front, r_side | 100 % | 100 % | 0.97–1.0 | Upright front or 3/4. |
| q_squat | 100 % | 100 % | quads 0.0–0.35 for f0–17, then 1.0 | Close-up: hips and legs are guessed, and the gate correctly hides the quads. |
| b_side | **69/77** | 77/77 | 0.96 (near side) | Full model drops frames in profile; heavy doesn't. |
| l_back | **23/145** | 145/145 | heavy 0.99 | **Heavy "detects" with high confidence but the skeleton is wrong** (see failures). |
| inv_side | 37/37 | 37/37 | 0.85–0.99 | **Skeleton scrambled while confidence stays high.** |
| inv_top | 90/90 | 90/90 | pecs and lats 0.97, quads 0.6 → 0.03 | Upper body roughly right; hips and legs unreliable. |

**Jitter.** Anchor landmarks are shoulders, elbows, wrists, hips and knees. "HF residual" is the RMS
distance from the zero-phase track.

| Clip | Accel RMS px/frame²: raw → One Euro → zero-phase | HF residual raw → One Euro (px) | Body scale |
|---|---|---|---|
| q_split | 24.8 → 10.2 → **1.9** | 8.4 → 6.3 | 307 px |
| q_intro | 19.2 → 8.8 → **3.3** | 8.0 → 7.3 | 380 px |
| b_rev | 32.8 → 21.2 → **2.8** | 11.5 → 10.0 | 208 px |
| r_front | 42.1 → 21.3 → **4.4** | 15.7 → 10.8 | 431 px |
| q_squat (incl. close-up) | 102 → 65 → **12.8** | 44 → 39 | 288 px |

- **Raw MediaPipe wobbles about 2.5–4 % of body scale per frame.** On a filled red region that reads as
  "boiling" edges.
- **One Euro halves the acceleration but lags about 1 frame.**
- **Zero-phase Gaussian (σ = 1.5) removes the visible jitter with no lag.** `mus\jitter_traces.png` shows it
  tracking the true curve through rep turnarounds. Because TOB renders offline, **use zero-phase**.

**What I looked at:**
- **`mus\q_intro_compare.jpg`: clean frame | ours (quads) | Jeff's own quad glow.** Ours sits on the same
  exposed thigh area between shorts hem and knee, in Triple Red with skin shading kept. Jeff's is a flatter,
  more opaque orange with a crisp lower edge. Ours also tints the shorts dark red and has a faint halo.
  **Placement: as believable as Jeff's simple glow.**
- **`mus\b_rev_full_sheet.jpg`:** front delt and biceps on the near arm track the curl through the top
  position.
  - The far arm fades out because MediaPipe gives that elbow visibility 0.6. That is conservative, but the
    arm is visible.
  - The pec tint lands correctly on the tank top, where it reads as a stain on fabric.
- **`mus\r_front_full_sheet.jpg`:** delts and biceps are clean on a bent-over row with the legs hidden by the
  plate. Lats are hidden by the arms and the black top (correct).
- **`mus\r_side_full_sheet.jpg`:** good on the rower. On f0, with two people, it picks the bigger (standing)
  Jeff, so subject choice needs a hint.
- **`mus\q_split_all_sheet.jpg`:** all five muscles are placed sensibly on a T-shirted lifter. On clothing it
  reads as painted fabric, not anatomy.
- **`mus\b_side_heavy_side_sheet.jpg`:** side view. Delt and anterior arm are roughly right, but the
  teardrop is a guess at where the biceps is in profile.

### Where it fails
1. **Back views and close-ups** (`mus\l_back_heavy_back_sheet.jpg`).
   - The full model mostly finds nothing.
   - The heavy model returns a confident skeleton with shoulders about 70 px too low and too narrow, and
     elbows *inside* the back.
   - Facing flips between −1 and +1 15 times in 145 frames: left/right are mirrored on a rear view.
   - Result: the "lats" landed on the spinal erectors. **That is a wrong-muscle error with confidence 0.99.**
2. **Inverted or horizontal bodies** (`mus\inv_side_full_sheet.jpg`, `mus\inv_top_full_sheet.jpg`). In the
   dragon flag, hips, knees and shoulders scramble. In the side view the red lands on the shorts and glutes.
   Visibility stays 0.85–1.0. In the overhead view the upper body is usable but the legs aren't. Expect the
   same for handstands, levers and human flags.
3. **Pure side profile.** The full model drops 10 % of frames. The far-side limbs are guessed. Biceps vs
   triceps can't be told apart from 2D landmarks (only a nose-direction heuristic).
4. **Occlusion.**
   - Plates and bars hide knees and hips (`r_front`); handled by per-side gating.
   - Arms cross the torso; handled by subtracting the arms from pecs and lats.
   - Burnt-in captions and graphics inside the matte also get tinted (seen in `l_back`), so highlights must
     be rendered **before** captions.
5. **Two people in frame:** it picks the largest pose, which isn't always the demonstrator.
6. **Clothing:** on T-shirts and shorts it's a tint on fabric. It is only convincing on skin.

**A failure detector that works** (`plausibility.py`, `mus\plausibility.json`). MediaPipe visibility can't
be trusted, so measure geometry instead: the 95th percentile of frame-to-frame relative change in bone
length, plus left/right flips.

| Clip | Upper arm p95 | Torso p95 | Facing flips | Verdict |
|---|---|---|---|---|
| q_intro, q_split, b_rev, r_front, r_side | 0.04–0.10 | 0.03–0.09 | 0 | Good. |
| q_squat | 0.22 | 0.12 | 0 | Marginal: the close-up part. |
| l_back (heavy) | 0.26 | 0.10 | **15** | Bad. |
| inv_side | 0.90–1.04 | 0.45–1.26 | 0 | Bad. |
| inv_top | 0.70–1.39 | 0.18–0.33 | 0 | Bad. |

A rule of **upper arm or torso p95 > 0.15, or any facing flip → no on-body highlight; use the anatomy figure**
separated every good shot from every bad one in this set. Thigh length is too noisy to use, because shorts
and plates occlude it.

### Verdict per Jeff element (body)

| Jeff element | Verdict | Evidence |
|---|---|---|
| Feathered red glow on the named muscle, tracked to a front or 3/4 demonstrator: quad glow (#21 0–2.9 s), biceps (#3 26.7 s, #9), rear/front delt (#3 6.27 s) | **Can do with work** | `q_intro_compare`, `b_rev`, `r_front`, `r_side`. Needs zero-phase smoothing, gating, and an approved still. |
| The same on side-profile shots (#3 8.7 s biceps, #9 39 s) | **Can do with work, low certainty** | `b_side`: heavy model plus `--view side`. Biceps vs triceps is a heuristic. |
| Lats / mid-back glow on rear shirtless close-ups (#3 Shots #4, #12) | **Can't** (pose route) | `l_back`: wrong skeleton, mirrored L/R, wrong muscle at confidence 0.99. Use a static or planar-tracked hand-placed mask, or SAM, instead. |
| Skin-blended striated anatomy illustrations warped onto the body (#3, #9, #11, #21 POV thighs) | **Can't** with this tool | It needs bespoke anatomy art plus mesh warping (Mocha / AE). A pose skeleton only gives a rigid limb frame. The nearest equivalent: warp a muscle illustration PNG along the limb with the same landmarks (not tested). |
| Any highlight on inverted or horizontal bodies (#11 dragon flag 3-colour core map) | **Can't** (pose route) | `inv_side`, `inv_top`. |

---

## 3. Integration

**Planar labels**
- **Output:**
  - `_overlay.mov`: ProRes 4444 with alpha, full 1080×1920 at 30 fps. About 6–17 MB for 1.5–3.5 s.
  - Alternatively, use `_track.json` directly: per-frame homographies and the 4 label corners. A HyperFrames
    or Playwright renderer can apply them as CSS `matrix3d` corner-pins on any HTML element. That keeps
    fonts, Arabic and animation in the house renderer, and needs no pre-rendered video.
  - Motion blur would then need a CSS or canvas approach. The Python path already blurs.
- **Speed at 1080×1920 / 30 fps:**
  - Tracking: about 40–120 ms per frame in full mode, or 7–15 ms per frame in KLT mode.
  - Rendering: about 45–65 ms per frame.
  - Total: about 5–10 s for a 3 s shot.
- **Fonts and Arabic:**
  - The Pillow wheel here has **no raqm, FriBiDi or HarfBuzz** (`features.check('raqm') == False`), so
    Pillow can't shape Arabic.
  - Workaround (tested): render the label in Chrome headless with a transparent background. I used Bebas
    from `design/tripleonebars/fonts` plus Cairo variable from google/fonts (fetched into the spike folder),
    then passed it to `--label-png`. The output was correctly shaped (`out\k_lunch_ar_crop.jpg`).
  - The `matrix3d` route gets the same result for free.

**Muscle highlights**
- **Output:** a grey muscle matte (`_musclematte.mp4`; alpha already clipped by the person matte), plus a
  preview comp.
  - Joining a reel needs a blend mode (tint or multiply), not a plain alpha "over".
  - So either the compositor applies `mix-blend-mode: multiply` or `color` with a red layer masked by the
    matte;
  - or this script renders the final plate, and graphics and captions go on top.
  - A ProRes 4444 straight-alpha "red layer" fakes multiply only on mid-tones.
- **Speed:** about 0.35–0.5 s per frame including pose and RVM, so roughly 1 minute per 5 s demo on CPU.
- **Fonts and Arabic:** not applicable; muscle names come from the anatomy-figure component.

---

## 4. Install footprint and licences
- **`vendor\.venvs\track`: 392 MB.** mediapipe pulls **opencv-contrib-python**, so installing `opencv-python`
  as well is redundant (it's a duplicate cv2 and both load). For production, install `mediapipe numpy pillow`
  only.
- **Models:** `pose_landmarker_full.task` 9.4 MB and `pose_landmarker_heavy.task` 30.7 MB, both in the spike
  folder.

Licences (from package metadata and the model card):
- **MediaPipe 1.5.0:** `License: Apache 2.0`.
- **Pose Landmarker models (BlazePose GHUM 3D):** the model card states "LICENSED UNDER Apache License,
  Version 2.0".
- **opencv-python / opencv-contrib-python 5.1:** `License: Apache 2.0`.
- **numpy:** `BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0`.
- **Pillow:** `MIT-CMU`.
- **matplotlib** (only used for plots): PSF-style "License agreement for matplotlib".
- **Cairo font:** SIL OFL 1.1 (google/fonts `ofl/cairo`).

All of these are permissive. Commercial use by a small Egyptian gym brand is fine. Apache 2.0 needs its
licence and NOTICE text kept if the code is redistributed; nothing applies to the rendered videos.
SIFT's patent expired in 2020 and SIFT is in OpenCV main.

---

## 5. Recommended approach and its limits

**Planar callouts.** Adopt `planar_track.py` as the basis for a house `track_plane.py`.
1. The agent shows a grid still. The user, or the agent, picks 4 plane corners and the label quad on a
   mid-shot keyframe.
2. Run `--mode full --verify` at 0.5×.
3. Auto-fail the shot if the SIFT p95 is above 2 px or the rectified residual p95 is above 1 px, or if more
   than 20 % of frames are gated.
4. Hand `_track.json` to the renderer (`matrix3d`), or use `_overlay.mov`.
5. Use `--matte` from `scripts/matte.py` for people in front, and a SAM mask for equipment in front.

Limits:
- Only planar surfaces. Not curved machines, and not 3D wireframes.
- 4 corners must be chosen by hand.
- The plane must keep some texture in view. A dark carpet works; a plain matte wall may not.
- Whip pans are hidden, not tracked.

**On-body muscles.** Use MediaPipe **heavy** with zero-phase smoothing, per-side visibility gating,
`plausibility.py` as a hard gate, the RVM matte, and the "tint + soft glow" look on skin. The spec's
"multiply, no glow" look is better on clothing. Always show an approved still per beat, as in the spec's
wrong-muscle guard. The shoot plan should favour front or 3/4 angles, full body or at least hips to head, and
skin showing for the target muscle.

What to expect per calisthenics move:

| Move | Expected | Why |
|---|---|---|
| **Push-ups** | Partly works | Front-low or 3/4 views work for delts and pecs. The body is horizontal and pecs face the floor, so a side view is usually the only clear angle: delt/triceps with low certainty. Hide pecs. |
| **Squats** | Works | Front and 3/4: quads tested (`q_split`, `q_squat` once full body). Deep squats foreshorten thighs and shorts cover them. |
| **Dips** | Likely works | Upright front or 3/4: pecs, front delts and triceps. Bars may occlude elbows; gating handles it. |
| **Pull-ups** | Front view probably OK, back view not | The body hangs upright with arms overhead. Lats are the target, but a back view is exactly the `l_back` failure: mirrored L/R. The front view puts lats as side wings and biceps facing the camera. Untested; needs a test on TOB footage. Gate with `plausibility.py`. |
| **L-sit** | Upper body partly works | Torso upright, legs horizontal. Quads foreshortened from the front. A side view is best for the shape but weak for muscles. |
| **Handstands, levers (front/back), human flag, dragon flag** | **Don't use on-body** | Inverted or horizontal: scrambled skeletons with high confidence (`inv_side`, `inv_top`). Use the separate anatomy figure, as the spec's fallback already says. |

**Not tested** (good follow-ups):
- TOB's own footage, especially pull-ups from the front and back, and dips.
- Warping an anatomy-art PNG along limb landmarks to approach Jeff's illustration look.
- SAM-based per-muscle masks with a hand-placed first frame as a pose-free alternative for back shots.

## 6. Problems and caveats
- **The burnt-in graphics in Jeff's footage contaminate both tests.**
  - Price tags and captions fall inside the planar regions. ECC rejected them on `g_wall`; they slightly
    hurt `k_bfast`.
  - Anatomy overlays and captions got tinted by the muscle pass.
  - Clean TOB plates will behave better, not worse.
- **The verification is itself imperfect.**
  - SIFT is biased by non-planar features (wall plates) and finds nothing on dark carpet.
  - Phase correlation fails on strongly motion-blurred granite (it returned about 300 px wrong peaks on
    `k_lunch`), so it was used only on the gym clips.
  - Each clip had at least one working check.
- **The MediaPipe "detected" count and visibility are not quality signals.** Never use them alone.
- **The muscle geometry is hand-tuned** (u, v) polygons and teardrops. On very different builds or extreme
  poses it will need per-muscle tuning, which the spec already lists as open.
- **Windows tooling quirks:**
  - ffmpeg `-frames:v 1` to `.png` needs `-update 1`.
  - Files written by a shell sometimes weren't visible to the read tool for a few seconds.
  - Chrome headless logs a harmless policy-signature error.
- **No GPU acceleration for pose on Windows Python.** All timings are CPU.
- **Internal-only footage.** Every comp and still in the spike folder contains Jeff Nippard footage. None of
  it may be committed or delivered.
