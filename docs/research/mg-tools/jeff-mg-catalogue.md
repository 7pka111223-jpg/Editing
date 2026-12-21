# Jeff Nippard motion-graphic and VFX catalogue (21 Shorts)

A catalogue of every distinct motion-graphic and VFX **element type** in Jeff Nippard's top 21 Shorts. Duplicates
across Shorts are merged into one type. For each type it gives what the element is, how it moves, how it is
anchored, which build class it needs, how it translates to TripleOneBars (TOB) and which TOB formats use it.

This is a reading task: no rendering. It is built only from the 21 cards
(`docs/research/shorts-fitness-sports/cards/NN-<id>.md` and `.json`) and their sections Hook, Captions, Motion
graphics, Rotoscoping, Camera, Transitions and Ending. TOB rules come from `design/tripleonebars/README.md`,
`docs/research/mg-tools/README.md` and `docs/superpowers/specs/2026-12-21-tob-reels-design.md`.

## How to read this

- **Card ranks:** `#N` is the card rank, for example `#11` = `cards/11-eLCBC6fjtQU.md`.
- **Timestamps:** in seconds, from the cards. A shot number (`Shot #13`) is the card's own shot index.
- **Frequency:** "Shorts" counts how many of the 21 Shorts use the element; "instances" counts uses.
- **Motion:** "Motion" gives the in/out timing and easing **as recorded in the cards**. "Not recorded" means the
  card gives no timing. The cards almost never name an easing curve. The words they use are "smooth", "eased",
  "cubic S-curve" (#11), "hard-pop" and "pops".
- **Anchoring:**
  - **screen-fixed:** placed in frame space;
  - **parented:** moves with a digital zoom of the plate;
  - **planar-tracked / 3D-camera-tracked:** locked to a wall, floor or object in the scene;
  - **body-tracked:** follows a moving body part.

  **Matte = yes** means a person or object matte puts part of the scene in front of the graphic (the "depth
  sandwich": plate, then graphic, then matte).
- **Build classes:**
  - **(a)** 2D HTML/CSS/SVG card or overlay, screen-fixed.
  - **(b)** 2D overlay plus a person or object matte (depth sandwich, tint, outline or cut-out).
  - **(c)** 3D object render (extruded, metallic or lit object).
  - **(d)** Planar- or 3D-camera-tracked to the footage.
  - **(e)** Body-tracked (pose or mesh) on a moving person.
  - **(f)** Footage manipulation: punch-in, pan, split, speed ramp, freeze or transition.
- **TOB formats:**

  | Code | Format |
  |---|---|
  | TB | Technique breakdown |
  | MB | Myth-busting |
  | QZ | Quiz |
  | TR | Transformation |
  | CA | Class announcement |
  | AI | Athlete interview |
  | SF | Scientific fact |
  | LB | Level breakdown |
  | LO | Ladies Only promo |
  | LG | Lead generation |
- **TOB translation defaults:**
  - **Colour:** Triple Red `#E10600` is the only accent, on one thing per frame. Bases are onyx `#0A0A0A`,
    graphite `#1A1A1A` / `#262626` and chalk `#F4F4F4`.
  - **Type:** Bebas Neue uppercase for display, Inter 700 uppercase for labels, JetBrains Mono 700 for numbers,
    timers and HUDs, Cairo 900 for Arabic.
  - **Shape:** square corners (0–4 px).
  - **Motion:**
    - **Enter:** fade, rise 50→0 px and blur 8→0 over 0.35 s.
    - **Exit:** 0.3 s fade with a 20 px lift.
    - No overshoot.
  - **Glows:** allowed in TOB colours (spec §Decided).
  - **Levels:** always the English words WARRIORS, SPARTANS and LEGENDS.

  Two spec rules matter here:
  - **Female coaches and Ladies Only:** on-body muscle highlights are never used for female coaches (Farah,
    Rowaida, Donia) or in Ladies Only reels. They use the separate anatomy figure.
  - **PiP:** the picture-in-picture is square, not round.
- **Jeff's colour codes need remapping.** He uses green for correct and red for wrong (#8, #12), green, yellow
  and red tiers and arcs (#6, #9, #18, #19), and red for target and orange for competing muscles (#19). TOB has one
  accent, so the mapping is:
  - **red:** the target, correct answer or current level;
  - **chalk:** secondary or assisting;
  - **graphite:** inactive or wrong;
  - **desaturate to mono:** "wrong" or "myth".

## Patterns across the 21 Shorts (for context)

- **Mattes are the backbone:**
  - **`subject_cutout: true`:** 17 of 21 Shorts (#1, #2, #3, #5, #7, #8, #9, #11, #12, #13, #14, #15, #16, #17,
    #18, #19, #21).
  - **`text_behind_subject: true`:** 8 Shorts (#7, #9, #11, #15, #16, #18, #19, #20).
  - **No subject cut-out:** only #4, #6, #10 and #20. #4 and #10 still use object masks and machine occlusion,
    and #20 mattes a hand and tongs in front of `DAY 275`.
- **Digital moves on locked 4K plates:**
  - **Live-action plates:** 15 Shorts (#1, #2, #3, #4, #6, #8, #9, #11, #12, #14, #15, #16, #18, #19, #21).
  - **Stills or graphics only:** #5 and #20.
- **Nearly all cuts are hard cuts.** Energy comes from graphics inside the shot rather than transition presets
  (#3, #9, #15, #19).
- **Graphics carry SFX.** Most pops, dings and whooshes land on a graphic's first frame: #1 dings, #4's 11
  hits, #15's ding/pop titles, #21's medal pops.

---

## A. Rankings, levels and structure

### A1. Tier-list board (TOB: level ladder)

- **Where:**

  | Short | Use |
  |---|---|
  | #6 | Mystery blurred card, `0.10–1.17 s`. Pop-ups at `9.20`, `17.50`, `28.50`, `37.90` and `44.63 s`. `S+` expansion `53.19–58.93 s`. |
  | #9 | Hub at `0.00–3.60 s`, then 9 hub returns (Shots #5, #8, #12, #16, #19, #22, #25, #27, #30) to `80.77 s`. |
  | #18 | Blurred hook `0.00–2.97 s`, then persistent `5.11–57.96 s` across 8 scenes. |
  | #19 | Reveal `0.00–0.40 s`, then 8 host shots to `55.13 s`. |
- **Frequency:** 4 Shorts. It is the spine of each of them (#9: 10 hub shots; #18: 8 scenes; #19: 8 shots; #6: 6
  pop-ups).
- **Look:**
  - **Rows:** S–D (#6, #9, #19) or S–F (#18), colour-coded from red or coral at S down to green at the bottom:
    - #6: S coral-red, A peach, B amber, C pale yellow, D pastel green;
    - #18: S red down to F bright green.
  - **Panel:** a dark charcoal board (#18) or a dark-grey right tray (#19). A glowing neon border runs red to
    green (#18, #19).
  - **Contents:**
    - white-bordered square exercise thumbnails (#9, #19), or condensed white text stamps such as `PPL` (#6);
    - a new coral-red `S+` row grows above S in #6.
  - **Teasers:** #18 and #19 open with blurred placeholder thumbnails of the finished board.
- **Motion:**
  - #19: the board slides left **out from behind Jeff** in `0.00–0.40 s`. The S row flashes dark red at
    `~1.3–2.7 s`.
  - #18: the S row flashes crimson at `~1.2–1.8 s` and the F row green at `~2.2–2.6 s`. On each verdict the tier
    row flashes its pastel tint.
  - #6:
    - the mystery card pops at `0.10 s` (soft pop SFX) and fades at `1.13–1.17 s`;
    - pop-ups "scale/pop" into the lower centre (`y ≈ 820–1450 px`);
    - at `44.63 s` the board scales up "from small to full size";
    - the `S+` row "expands upward".
  - Easing is not recorded beyond "smoothly".
- **Anchoring:**
  - screen-fixed, no matte (#6);
  - fixed in the scene behind the person, with a matte (#9, #18, #19);
  - **planar-warped onto the angled sauna wall** in #18 (`10.98–17.99 s`).

  All 2D.
- **Build class:** (a) for #6; (b) for #9, #18 and #19; (d) for #18's sauna shot.
- **TOB:** a three-row ladder on an onyx panel with LEGENDS / SPARTANS / WARRIORS labels in Bebas and chalk
  hairline dividers. The current row or the LEGENDS tag is red, with a red glow only on the active row. Blurred
  teaser thumbnails, with the coach matted in front.
- **TOB formats:** LB, TB, MB, QZ, CA, LO.

### A2. Tier placement drop (live card flies into its row)

- **Where:**

  | Short | Use |
  |---|---|
  | #9 | A white-bordered square preview rises from the bottom-left and docks in its row on each of 9 hub shots. |
  | #19 | A **live moving** square clip with a white ALL-CAPS label beneath (`53–74 px`, `y ≈ 1460–1565 px`) scales down and flies into its row in `~0.3 s`. 7 drops: `9.77`, `15.97`, `22.00`, `30.10`, `37.57`, `46.37`, `53.17 s`. |
  | #18 | The thumbnail moves from the bottom bank into its tier at each verdict (`10.28`, `17.10`, `23.6`, `31.20`, `38.8`, `45.35`, `50.95`, `57.60 s`) as the row flashes. |
  | #6 | A text stamp such as `PPL → A` or `BRO SPLIT → C` drops into the row. |
- **Frequency:** 4 Shorts, about 30 drops.
- **Motion:** `~0.3 s` fly-in (#19). Other timings are not recorded.
- **Anchoring:** screen-fixed. When the board is behind the person (#9, #19) the card passes behind the matte; the
  bank in #18 sits above Jeff. 2D.
- **Build class:** (a), (b) when the board is behind the coach.
- **TOB:** a square, chalk-bordered clip card with a Bebas move name. It flies to its level row in 0.35 s on a
  calm ease; the row fills red for about 0.3 s, with a ding.
- **TOB formats:** LB, TB, QZ, MB.

### A3. Roadmap grid / unranked card bank

- **Where:**
  - **#18:** a centred 2×4 bank of 8 labelled square photo tiles (`5.11–57.60 s`). It shrinks as cards are
    ranked, from 2 rows to 1 at `31.53 s`, ending on one `SLEEP` card (`45.7–57.6 s`). It is the topmost layer.
  - **#17:** a 13-decade blurred thumbnail grid (`0.00–1.93 s`). Rows pop at `~0.20`, `~0.40` and `~0.80 s`;
    the `2020s` card pops in **behind** Jeff's head. The grid pans off left at `1.93 s`.
- **Frequency:** 2 Shorts.
- **Motion:** the row pops in #17 are about 0.2 s apart, then the grid pans off left. The other timings are not
  recorded.
- **Anchoring:** screen-fixed, 2D. Matte only for #17's last card.
- **Build class:** (a), plus (b) for #17.
- **TOB:** a graphite tile grid with chalk Bebas labels, used as an on-screen table of contents (classes, moves).
  Tiles leave or dim to graphite as they are covered.
- **TOB formats:** LB, CA, TB, LG.

### A4. Split-screen ladder (progressive tiered split)

- **Where:** #11, Shot #10, `21.90–31.33 s`.
- **Frequency:** 1 Short, 1 instance of 9.4 s.
- **Look:**
  - three stacked 16:9 live clips separated by glowing white horizontal rules;
  - colour-coded pill badges with stacked exercise sub-labels:
    - green `LEVEL 1` + `LYING LEG LIFTS` (`y ≈ 21–169 px`);
    - yellow `LEVEL 2` + `BENT-KNEE / DRAGON FLAG` (`y ≈ 675–870 px`);
    - orange-red `LEVEL 3` + `DRAGON FLAG` (`y ≈ 1309–1453 px`).
  - The caption nests inside the middle panel (`y ≈ 681–755 px`).
- **Motion:**
  - timed Gaussian **blur-to-sharp** reveals unlock each row while the rows already unlocked keep playing;
  - at `31.33 s` the whole canvas blurs and zooms as the background of an archival PiP (see H2).
  - Per-row durations are not recorded.
- **Anchoring:** screen-fixed layout. 2D. No matte.
- **Build class:** (f) for the split and blur, (a) for the badges and rules.
- **TOB:** the most on-brand element in the set. Rows read **WARRIORS → SPARTANS → LEGENDS**:
  - a square onyx level tag on each row, with the LEGENDS tag red;
  - chalk 2 px separators;
  - each row unlocks with a blur 8→0 that matches TOB's enter.
- **TOB formats:** LB, TB, CA, LO, TR, LG.

### A5. 3D rank medal / crown

- **Where:**
  - **#21:** glossy metallic laurel medals with red ribbon tails:
    - bronze `#3`, `~4.00–5.90 s`, above the head (`y ≈ 340–560 px`);
    - silver `#2`, `~14.40–16.07 s` (pop SFX at `14.70 s`);
    - gold `#1` teaser **below the sneakers**, `~39.60–42.90 s` (`y ≈ 1350–1485 px`);
    - gold `#1` above the head with the outline glow, `~47.95–49.25 s`.
  - **#11:** a metallic gold jewelled **crown tracked onto Jeff's head** and a gold medal on a ribbon tracked
    onto his chest, `9.80–10.77 s`, under `ELITE`, during a `0.70 s` freeze.
- **Frequency:** 2 Shorts, 5 instances.
- **Motion:** "popped in", with SFX. Exit timing is not recorded.
- **Anchoring:**
  - #21: screen-fixed near the subject, not tracked;
  - #11: head- and chest-tracked during a freeze (the freeze makes the tracking trivial).

  3D-looking (glossy metal).
- **Build class:** (c), plus (e) for #11.
- **TOB:** a 3D extruded square plate in onyx metal with a chalk face. The level word (WARRIORS / SPARTANS /
  LEGENDS) or a rank number is in Bebas, with a red edge glow on LEGENDS or #1. No laurels, no other colours.
- **TOB formats:** LB, TB, QZ, AI, TR.

### A6. Weekly schedule calendar column

- **Where:** #6, `1.17–58.93 s`. Six calendars, one per split: `1.17`, `10.47`, `19.70`, `30.10`, `39.47`,
  `45.90 s`.
- **Frequency:** 1 Short, persistent.
- **Look:**
  - a dark textured grid in the left column (`x ≈ 25–380 px`) with grey `SUN–SAT` day tabs and a header bar with
    the split name;
  - front and back anatomical silhouettes colour-coded by day: `PUSH` pink, `PULL` yellow, `LEGS` red, `REST`
    grey.
- **Motion:**
  - slides in from the left in `1.17–1.30 s`;
  - translucent cell washes in olive-yellow (`5.0 s`) and blue (`7.1 s`);
  - the grid upgrades from 3 days to 5 days in place at `24.6 s`;
  - a live cell edit at `43.3 s` (`SAT REST` becomes `ARMS/DELTS`) happens during a `+51.5%` punch-in over the
    composite.
- **Anchoring:** screen-fixed, but **inside the zoomed composite**: the punch-in scales the calendar with the
  plate. Jeff is framed right-of-centre to leave the left third free. 2D.
- **Build class:** (a).
- **TOB:** a class timetable column. Days in JetBrains Mono, class names in Bebas, and a level tag per class. The
  highlighted class cell is red.
- **TOB formats:** CA, LB, LO, LG.

### A7. Timeline ruler / rail

- **Where:**
  - **#20:** a persistent 365-day scrolling ruler, `7.03–10.50 s`, across 4 cuts. White tick marks scroll right
    to left past a bright vertical centre indicator, with a moving `2025` marker and a glowing yellow odometer to
    `365 DAYS`.
  - **#17:** a thin white rail (`y ≈ 151 px`) with 13 shadowed light-grey decade boxes, `1.93–143.79 s`. It
    glides right to left on 13 eased pans that shorten from `~1.0 s` early to `~0.63 s` late.
  - **#14:** chronological time pills (`MEAL 1 - 10:00am` … `MEAL 3 - 8:00pm`, `3.87–44.30 s`) play the
    timeline role (see B1).
- **Frequency:** 2–3 Shorts.
- **Motion:** eased pans, `~1.0 → 0.63 s` (#17).
- **Anchoring:** screen-fixed, 2D, no matte. In #17 the presenter cut-out sits in front (see E8).
- **Build class:** (a).
- **TOB:** a chalk tick ruler on onyx with a red playhead and a JetBrains Mono `WEEK 12` / `DAY 90` counter.
  Chapter labels in Bebas.
- **TOB formats:** TR, LB, AI, CA.

---

## B. Titles and labels

### B1. Section / chapter banner (persistent or per chapter)

- **Where:**

  | Short | Use |
  |---|---|
  | #1 | Persistent `WHO IS THE NATURAL?`, `5.40–34.60 s`, top band (`y ≈ 162–249 px`). Heavy condensed ALL-CAPS white with an outline. Removed at `34.60 s` to signal the reveal. |
  | #2 | Three glowing challenge banners: fiery-orange `CHALLENGE ONE` (`29.0 s`) then white `BENCH PRESS` (`29.7 s`); yellow-lime `CHALLENGE TWO` (`84.4 s`) + `WEIGHTED PULL UPS` (`85.7 s`), anchored bottom-centre; red `CHALLENGE THREE` (`125.0 s`) + `STRICT CURL` (`126.3 s`). Whooshes at `29.6` and `85.6 s`. |
  | #7 | 7 solid white rectangular top banners with bold condensed black ALL-CAPS (`BREAKFAST` … `BEFORE BED`), box `y ≈ 160–320 px`. Hard-cut in at `4.10`, `16.47`, `21.00`, `30.37`, `34.87`, `40.40`, `49.20 s`. |
  | #14 | 6 white rounded chapter pills with a soft glow: `2000 CALORIES`, then `MEAL 1 - 10:00am`, `WORKOUT - 12:00pm`, `MEAL 2 - 3:00pm`, `SNACK - 6:00pm`, `MEAL 3 - 8:00pm` (`3.87–44.30 s`, times in blue). |
  | #20 | Chapter stamps: `DAY 1` (`5.23 s`); `DAY 115` (`29.60–33.20 s`, held across a jump cut); `END OF BULK` HUD (`33.20–36.87 s`); `1 YEAR LATER` (`39.90 s`). Glowing yellow for milestones, white for structural stamps. |
- **Frequency:** 5 Shorts, about 25 banners.
- **Motion:**
  - two-line banners stagger by `0.7–1.3 s` (#2);
  - hard cuts (#7);
  - held across cuts (#14, #20).
  - Other timings are not recorded.
- **Anchoring:** screen-fixed, 2D. Persistent banners survive cuts.
- **Build class:** (a).
- **TOB:**
  - a square onyx bar with a Bebas title and one red keyword;
  - TOB enter and exit;
  - persistent variants stay through cuts;
  - English parts in Bebas, Arabic in Cairo 900.
- **TOB formats:** all 10 (TB step labels, MB `MYTH` / `FACT`, QZ `QUESTION 3`, TR `WEEK 1`, CA, AI, SF, LB, LO,
  LG).

### B2. Exercise / move title (front layer, glowing)

- **Where:**
  - **#19:** 7 large glowing white ALL-CAPS titles (`~80–120 px`, soft white glow): `2.73–5.07`, `11.33–13.00`,
    `16.77–17.90`, `24.63–26.17`, `31.87–34.40`, `38.33–42.13`, `47.87–53.17 s`.
  - **#9:** lower titles: `BARBELL ISOMETRIC HOLD`, `FARMER'S CARRY`, `HAND GRIPPERS`, and
    `PREACHER HAMMER CURLS`, which **scales with the `0.65 s` punch-in** at `73.53–74.20 s`.
  - **#18:** 8 ALL-CAPS category title cards (`COLD PLUNGE` … `SLEEP`).
  - **#10:** glowing mint `DARK SIDE` and white `LIGHT SIDE` inside the doorways.
- **Frequency:** 4 Shorts, about 25 instances.
- **Motion:** not recorded beyond a hard appearance.
- **Anchoring:** screen-fixed, or parented to a digital zoom (#9). 2D. Some #19 titles pass behind the head (see
  B3).
- **Build class:** (a).
- **TOB:** the move name in chalk Bebas with a soft chalk glow and an onyx level tag beside it (`SPARTANS`).
  Arabic name in Cairo underneath.
- **TOB formats:** TB, LB, QZ, MB, CA, LO.

### B3. Behind-subject hero title (text depth sandwich)

- **Where:**

  | Short | Use |
  |---|---|
  | #9 | 5 titles occluded by the head, hair, shoulders or dumbbells: `PLATE PINCHES` (drops behind Jeff `17.0–17.5 s` as he rises), `REVERSE GRIP CURLS` (`34.90–36.93 s`), `DUMBBELL WRIST CURLS` (`53.60–56.37 s`), `DUMBBELL WRIST EXTENSION` (`60.00–63.80 s`), `HAMMER CURLS` (`67.30–68.37 s`). |
  | #11 | Neon-green `DRAGON / FLAG` behind the raised thighs (`4.40–5.37 s`). Giant floor-textured crimson `ELITE` behind the head and arms (`9.80–10.77 s`), multiply-textured so the floor shows through. |
  | #15 | `1 REP MAX` ×3 (`3.82–4.60`, `5.69–6.57`, `7.36–8.23 s`). A **dual layer**: solid white with a glow behind Jeff, and an aligned hollow white outline on top of the matte, so the word reads and has depth. Also behind the steel pulldown upright. Hard-pops in over 1–2 frames on ding/pop SFX. |
  | #19 | `LYING DUMBBELL / REVERSE FLY` behind the head and ear (`16.77–17.90 s`). |
  | #20 | `DAY 275` behind a moving hand and kitchen tongs, which occlude and reveal the digits (`36.87–38.13 s`, object matte). |
  | #16 | `2,000 cans every day!` rises from **behind the top bathtub rim** (`52.73 s`). |
- **Frequency:** 6 Shorts, 13 instances.
- **Motion:** 1–2 frame hard pop (#15); "drops" (#9); "rises from behind" (#16). Other timings are not recorded.
- **Anchoring:** placed in the scene behind the subject, on a locked plate, with a person or object matte. 2D.
- **Build class:** (b).
- **TOB:** a Bebas uppercase level or move word behind the coach (for example `LEGENDS` behind the athlete):
  - solid chalk behind;
  - #15's 2 px hollow chalk outline in front;
  - one red word at most.
- **TOB formats:** TB, LB, MB, AI, CA, LO, TR.

### B4. Callout label + arrow

- **Where:**

  | Short | Use |
  |---|---|
  | #20 | Glowing yellow `BRAD` with a curved white arrow, hard-popped at frame 30 (`1.00–1.80 s`). |
  | #16 | `4,000 mg` under the gold spoon (`18.00–19.47 s`). `200 mg` with a white double-line arrow to the powder speck (`41.30–42.33 s`). |
  | #14 | Two-tone `59 GRAMS OF PROTEIN` (blue `59`) on the tabletop (`18.20–19.63 s`). `(NOT SPONSORED)` slides in from the left (`26.60–27.93 s`). |
  | #2 | Studio `265lbs` (`24.3 s`) and `165lbs` (`27.1 s`) labels in a split. |
  | #5 | `3 YEARS` label on the before/after card (`23.4 s`). |
  | #17 | Small white serif `(RECREATION)` disclaimer (`7.2–10.3 s`). |
  | #7 | Bold italic white weight labels (`1.5 cups`, `2 tbsp` …) with the price tags (see G2). |
- **Frequency:** 7 Shorts, about 30 instances.
- **Motion:** hard pop at one frame (#20); horizontal slide-in (#14). Other timings are not recorded.
- **Anchoring:** screen-fixed (#14's tabletop label sits flat on the table, close to planar). 2D. No matte.
- **Build class:** (a).
- **TOB:**
  - a Bebas number with an Inter 700 unit label;
  - a chalk arrow at a 3.2 stroke;
  - the number red when it is the frame's one accent;
  - disclaimers in Inter small caps.
- **TOB formats:** TB, SF, MB, TR, AI, LB, LG.

### B5. Name / credential card

- **Where:**

  | Short | Use |
  |---|---|
  | #2 | Lower third, `0.20–2.40 s`: white bold `Larry Wheels` over a dark translucent rounded pill `World's Strongest IFBB PRO`, over the guest's waist. Ding at `0.1 s`. |
  | #8 | Frosted-glass YouTube credential card, `0.20–2.93 s`: RP badge, name, `PhD Sport Physiology`, channel and `3.36M subscribers`; pop SFX. **Parented:** it scales with the `1.10–2.07 s` punch-in and shrinks/fades out at `2.87–2.93 s`. |
  | #12 | Dark-mode YouTube channel banner over the guest's chest, `0.10–1.60 s` (avatar, check, handle, subscribers, video count). |
  | #5 | `DR. CHRIS SULOWSKI` white condensed studio title (`12.90–15.33 s`). Fading-in Instagram profile header cards (`18.75–19.77`, `39.00–42.10 s`). |
- **Frequency:** 4 Shorts, 6 instances, always in the first 0.2 s for guests.
- **Motion:** pops at `0.1–0.2 s` with SFX; scales with the plate; out `0.06 s` (#8).
- **Anchoring:** placed over the guest's torso. Screen-fixed, or parented to the digital zoom (#8). 2D. No
  matte.
- **Build class:** (a).
- **TOB:** a square onyx tag:
  - the name in chalk Bebas;
  - the role or credential (`HEAD COACH`, years, a certification) in Inter 700 uppercase, tracked 0.06em;
  - the level tag (`LEGENDS` in red) when it applies;
  - in by 0.2 s;
  - **never print an unconfirmed handle**.
- **TOB formats:** AI, CA, LO, TB, MB, SF, LG.

### B6. Social-proof profile cards behind the head

- **Where:** #5, `0.40–5.23 s`. Two white-framed Instagram header and physique cards pop up **behind Jeff's
  rotoscoped head**: left at `~0.4–0.8 s`, right at `~0.8–1.2 s` (SFX at `0.73 s`). His hairline occludes their
  lower borders. The background is replaced (dark smoky).
- **Frequency:** 1 Short.
- **Motion:** pops staggered by `~0.4 s`.
- **Anchoring:** fixed in the scene behind the person, with a matte. 2D.
- **Build class:** (b).
- **TOB:** member or athlete cards in square chalk frames behind the coach, with **no other brands' UI** (the
  README bans other brands' logos). The handle is shown only if the member confirms it.
- **TOB formats:** TR, AI, LG.

### B7. Verdict stamp (X / ? / rubber stamp)

- **Where:**

  | Short | Use |
  |---|---|
  | #1 | Painted brushstroke red X's **behind** contestants (`7.50–8.50`, `9.30–10.43`, `13.10–13.63`, `15.33–17.10`, `19.00–19.50`, `22.0–22.9 s`), with clicks and pops. Glowing red `?` marks above heads (`13.10`, `15.33–17.10`, `32.10–34.60 s`). |
  | #3 | Textured red brushstroke X **on the bare back**, blended with the back's shadows (`14.50–15.77 s`). The loudest SFX of the Short, `-5.7 dBFS`. |
  | #9 | Distressed crimson `UNDERRATED` rubber stamp behind the head (`18.0–20.6 s`). |
  | #16 | Giant golden `?` composited on the back wall (`4.50–6.93 s`). |
  | #6 | Large orange-to-white gradient `?` on the mystery tier card (`0.10–1.17 s`). |
- **Frequency:** 5 Shorts, about 14 instances.
- **Motion:** "stamped" on the word with an SFX hit. Durations run from `0.5 s` (#1 at `19.0–19.5 s`) to about
  `2.6 s` (#9).
- **Anchoring:**
  - #1, #9: behind the subject, with a matte;
  - #3: blended onto the body, body-tracked;
  - #16: planar on the wall;
  - #6: screen-fixed.
- **Build class:** (b), (e) for #3, (d) for #16.
- **TOB:** `MYTH` / `FACT` / `X` stamps. A clean square-bordered Bebas stamp or a 2-stroke X in red; `?` in
  chalk. No brush texture or gradient (off-brand). With a buzz or stamp SFX.
- **TOB formats:** MB, QZ, TB, SF.

---

## C. Data and evidence cards

### C1. Evidence / study card (paper + highlighter sweep)

- **Where:**

  | Short | Use |
  |---|---|
  | #12 | JSCR paper screenshot (Kassiano et al.), `49.50–54.17 s`. Yellow highlight sweeps over the title (`50.7–53.6 s`), then a white ROM schematic (`FULL RANGE` vs `LENGTHENED PARTIALS`) pops over the centre. |
  | #13 | Vigotsky et al. letter slides up over the bottom half (`28.37–28.70 s`). A translucent yellow highlighter swipes left to right (`29.00–29.50 s`). |
  | #16 | Giant PubMed paper wall **corner-pinned onto the angled lab wall** (`22.30–29.87 s`). Yellow strokes wipe across study titles; it stays locked through a `+47.2%` zoom and a `0.6 s` pan. |
  | #18 | 5 PubMed cards **behind Jeff's head or body**. Roberts 2015 (`5.20–7.80 s`). MSSE 2024 (`7.90–9.74 s`, hard-pops off). *Sports Med Open* review tilted in 3D on the sauna wall (`12.85–16.85 s`). Hendricks foam rolling (scales up `25.05–25.20 s`, dissolves out `28.70–28.86 s`). Afonso meta-analysis (`33.25–37.85 s`, dissolves out `37.50–37.87 s`). Each has an animated yellow title highlight. |
- **Frequency:** 4 Shorts, 8 instances.
- **Motion:**
  - slide up `0.33 s` (#13);
  - scale up `0.15 s` (#18);
  - highlighter sweep `0.5 s` (#13) to `2.9 s` (#12);
  - dissolve out `0.16–0.37 s` (#18).
- **Anchoring:**
  - screen-fixed (#12, #13);
  - behind the subject, with a matte (#18; in Stretching the whole torso and an outstretched hand pass in front);
  - planar or perspective-tracked to a wall (#16, #18 sauna).
- **Build class:** (a) / (b) / (d).
- **TOB:**
  - a chalk paper card with square corners and a source line in Inter 700 uppercase (journal, year);
  - a red highlighter sweep at about 30 % opacity, the frame's one red thing;
  - an Arabic one-line takeaway in Cairo;
  - the spec's "evidence card": **sources must be real and checked**.
- **TOB formats:** SF, MB, TB, LO.

### C2. Animated chart card (bar / line / forest plot)

- **Where:**

  | Short | Use |
  |---|---|
  | #5 | Dynamic-scale vertical Testosterone bar (`27.03–38.93 s`): a sage-green bar grows; Jeff's **cut-out torso** is plotted at `470`; the Y-axis rescales from `850` to `5,000` (red highlight) and back; Hussein is plotted at `689`. Reprise `46.63–49.07 s` adds Julian at `672`. |
  | #13 | Three EMG charts on dark translucent glassmorphic cards with glowing coloured borders and anatomical `FRONT / SIDE / REAR` shoulder icons. Yellow hypothesis chart slides up (`14.03–14.50 s`), bars animating in sequence. Blue chart (`33.10–46.03 s`): bars animate, then a **white dashed reference line draws** from the `FRONT` peak (`44.10–45.10 s`). Red chart **drops from the top** (`49.70–50.35 s`), bars shoot up (`50.60–52.57 s`). |
  | #16 | Frosted 100× bar chart (`29.90–37.07 s`, pop SFX `29.84 s`): tall blue `5000` vs tiny orange `50`, with a white down arrow. |
  | #18 | Charts embedded in the study cards: Muscle Mass Gain bars with icons (`5.20–7.80 s`), a hot-vs-cold line graph, and a Hedges' g forest plot (`35.6–37.6 s`). |
- **Frequency:** 4 Shorts, 8 charts.
- **Motion:** card slide `0.47–0.65 s`; bars grow in sequence; reference line draws in `1.0 s`; axis rescale.
- **Anchoring:** screen-fixed (#5, #13, #16); behind the subject (#18). 2D. Cut-outs live inside the chart (#5,
  #13).
- **Build class:** (a), (b) for #18.
- **TOB:**
  - an onyx panel with graphite bars and the key bar red;
  - values in JetBrains Mono, axes in Inter;
  - bars grow on a calm ease;
  - a chalk dashed reference line;
  - the coach's cut-out sits on the value (#5's trick) for hold times or reps by level.
- **TOB formats:** SF, MB, TR, LB, TB.

### C3. Frosted-glass info card / pill

- **Where:**

  | Short | Use |
  |---|---|
  | #16 | FDA card (`7.00–16.90 s`): blue logo, orange `ACCEPTABLE DAILY ALLOWANCE` pill, 5 line-by-line white reveals (click SFX `7.04 s`). `80kg/175lbs` frosted pill (`16.90–18.00 s`). Dark frosted **circular** `200 mg ASPARTAME` badge (`38.70–41.23 s`, pop SFX `38.64 s`). |
  | #7 | Frosted macro card above the plated food (`42.50–44.73 s`), "fades/tracks": `Stir Fry | $2.83` with colour-coded kcal, protein, fat and carbs. |
  | #5 | Frosted `Testosterone Levels` card with a chemical structure and a gauge, `13.90–18.70 s`, **held across the `15.33 s` cut** (see D2). |
- **Frequency:** 3 Shorts, 5 instances (the #8 credential card is in B5).
- **Motion:** pop in; line-by-line reveals (#16). Exit timing is not recorded.
- **Anchoring:** screen-fixed (#7 is near-tracked above the food). 2D.
- **Build class:** (a).
- **TOB:** replace frosted rounded glass with a **square onyx `rgba(10,10,10,.9)` panel** (the README's rule for
  text over footage):
  - lines reveal with TOB enter staggered about 0.15 s;
  - one red value;
  - Inter for sentences, Bebas for the number.
- **TOB formats:** SF, MB, TB, CA, LG, LO.

### C4. Frosted 3D price / counter card (depth-sandwiched)

- **Where:** #7 only, 7 instances:

  | Time | Card |
  |---|---|
  | `8.27–9.53 s` | `$1.50` badge **behind Jeff's foreground arm**. |
  | `18.37–19.40 s` | Thick 3D-extruded `$0.15` badge rotating on the Y axis from edge-on to front-facing (`18.37–18.87 s`). |
  | `20.33–21.00 s` | Counter `$0.01 → $0.05` above the fingers. |
  | `27.67–30.37 s` | Card **rises from behind Jeff's T-shirt shoulder** while counting `$0.66 → … → $2.01` (8 values). |
  | `31.13–32.87 s` | `$0.19 → $0.25` masked behind the mug rim and the thumb, with his shirt still visible through the glass. |
  | `32.87–34.87 s` | `$0.03 → $0.05`. |
  | `48.23–49.20 s` | Floating 3D frosted `M` logo rotating and fading in 3D perspective. |
- **Frequency:** 1 Short, 7 instances.
- **Motion:** 3D rotate in `0.5 s`; count-up over about `2.7 s`; rise from behind the shoulder.
- **Anchoring:** placed in the scene next to props, with a person/prop matte. 3D-looking (bevel, extrusion, Y
  rotation).
- **Build class:** (c) + (b).
- **TOB:** an extruded onyx slab with a chalk face and a JetBrains Mono value (price per session, kg, reps). A
  red edge glow on the hero value. It rises from behind the coach's shoulder via the matte.
- **TOB formats:** CA, LG, LO, TR, TB.

### C5. Rolling odometer / count-up counter

- **Where:**

  | Short | Use |
  |---|---|
  | #20 | `365 DAYS` odometer on the ruler (`7.03–10.50 s`). Day 1 stat cards rolling up to `165.0 lbs / 15.8%` and `164.3 lbs / 36.2%` (`12.83–20.93 s`). FINAL RESULTS odometers `0.1 → 2.7 lbs` (`42.07–44.53 s`), `0.5 → 10.1 lbs` (`48.40–50.57 s`) and `→ 29.8%` (`52.23–54.47 s`) with green ▲/▼ triangles. |
  | #7 | The price counters (C4). |
  | #2 | Live rep counters `0|0 → 34|35` in the scoreboard (D1). |
  | #9 | Stopwatch numerals `20 → 25` (`21.3–22.3 s`). |
  | #15 | `0:08 → 0:10` (`40.90–43.07 s`). |
- **Frequency:** 5 Shorts.
- **Motion:** rolling digits. Rates are not recorded except #2, where the counter follows the speed-ramped reps.
- **Anchoring:** screen-fixed. 2D.
- **Build class:** (a).
- **TOB:** JetBrains Mono 700 tabular digits rolling, landing on red with a tick SFX. A chalk ▲/▼ for the delta.
  Units in Inter (`KG`, `REPS`, `SEC`, `WEEKS`).
- **TOB formats:** TR, TB, QZ, LB, SF, LG, AI.

### C6. Comparison / summary table or grid

- **Where:**
  - **#5:** minimalist dark translucent two-row hormone table, `JULIAN` vs `HUSSEIN`, with cut-out thumbnails
    (`49.07–50.77 s`). The card notes an editor typo: a duplicated `LH (IU/L)` column.
  - **#7:**
    - a 16:9 4×2 daily-cost grid (`55.27–56.77 s`);
    - a sequential golden outline sweeps across each card (`55.27–56.00 s`);
    - then a solid white rounded pill pops centre-screen: `$8.92 / Total Daily Cost`.
  - **#14:**
    - 4 colour-coded macro pills pop top to bottom (`42.75`, `43.05`, `43.40`, `43.75 s`, about 0.33 s apart,
      with pop hits);
    - a `2000 CALORIES` pill with 3 circular meal thumbnails above the head (`2.27–3.87 s`).
- **Frequency:** 3 Shorts.
- **Motion:** outline sweep `0.73 s` across 8 cards; pill stagger `~0.33 s`.
- **Anchoring:** screen-fixed. 2D.
- **Build class:** (a).
- **TOB:**
  - square graphite tiles with a red outline sweeping across them;
  - the total in a **red field with white text**: the README's one hero moment per reel, best for the offer;
  - stacked square pills, not rounded.
- **TOB formats:** CA, LG, TR, LB, SF.

### C7. Before / after comparison card

- **Where:**
  - **#5:** transformation card (`19.77–25.03 s`). The before photo is on the left; the after pops in on the
    right with a bright green `→` and `3 YEARS` (`23.4 s`).
  - **#6:** `2024 → 2025` inset (`48.00–53.13 s`), a white-bordered dark card at the lower right with two photos
    and a white arrow.
  - **#17:** `1923` vs `2024` side-by-side (`26.40–32.20 s`) over a blurred backdrop.
  - **#20:** three `FINAL RESULTS` infographics (`42.07`, `48.40`, `52.23 s`):
    - Day 1 and Year 1 live clips side by side on black;
    - a yellow header, a white arrow with `1 YEAR`, ▲/▼ and an odometer.
- **Frequency:** 4 Shorts, 6 instances.
- **Motion:** the after pops in (#5); the odometer rolls (#20). Other timings are not recorded.
- **Anchoring:** screen-fixed. 2D. On #20 a black backdrop hides the seam with no matte.
- **Build class:** (a), plus (f) for #20's side-by-side live video.
- **TOB:**
  - a square split with a chalk divider and `BEFORE` / `AFTER` in Bebas;
  - a chalk arrow with the time span (`12 WEEKS`);
  - the delta in red JetBrains Mono;
  - real members only, with consent.
- **TOB formats:** TR, LG, LO, AI, LB.

### C8. Product / offer promo stack

- **Where:**
  - **#14:** MacroFactor UI stack (`32.57–34.00 s`) on the left half: `START YOUR FREE TRIAL` pill, logo, App
    Store and Google Play badges.
  - **#7:** 3D `M` logo (`48.23–49.20 s`, see C4).
  - #10 has only a verbal CTA.
- **Frequency:** 2 Shorts.
- **Motion:** not recorded.
- **Anchoring:** screen-fixed. 2D, or 3D for #7.
- **Build class:** (a), (c) for #7.
- **TOB:** the Offer / CTA card:
  - a red field with white Bebas (the one hero moment);
  - the DM keyword in JetBrains Mono;
  - `@tripleonebars`;
  - no app-store badges.
- **TOB formats:** LG, CA, LO.

---

## D. Persistent HUDs

### D1. Scoreboard HUD

- **Where:** #2. Three scoreboards:
  - Challenge 1, `34.80–82.00 s`;
  - Challenge 2, `92.20–123.77 s` (hidden during the replay);
  - Challenge 3, `131.60–149.37 s`.
- **Frequency:** 1 Short, 3 boards, about 110 s on screen.
- **Look:**
  - a frosted dark translucent rounded card (`y ≈ 256–475 px`) with a thin white border and hairlines;
  - Jeff and Larry headshot cut-outs;
  - live rep counters and a weight sub-label (`165lbs/74.8kg` → `265lbs/120.2kg`);
  - the winner's side fills green, with a green "Hulk" face swap at `79.8`, `117.4` and `143.4 s`.
- **Motion:** counters tick with the reps. In/out timing is not recorded.
- **Anchoring:** screen-fixed, persistent across cuts. 2D.
- **Build class:** (a).
- **TOB:** a square onyx head-to-head bar with two square headshots, JetBrains Mono scores and the leader in red.
  For coach-vs-member challenges.
- **TOB formats:** QZ, AI, TB, CA.

### D2. Gauge / meter HUD

- **Where:**
  - **#4:** `IMPORTANCE` speedometer (`2.67–21.72 s`, `25.63–44.94 s`):
    - a vector 5-wedge semicircle (red → orange → yellow → lime → green) inside a white `LOW / MEDIUM / HIGH`
      rim, with a white `IMPORTANCE` pill and an easing dark needle, bottom-left (`x ≈ 30–410`,
      `y ≈ 1140–1440 px`);
    - re-rated for each of 13 items;
    - **hidden** for the book gag (`21.72–25.63 s`);
    - stays rock-steady while the footage under it shakes (`39.28–42.78 s`).
  - **#5:** `Testosterone Levels` gauge, a green → yellow → red gradient bar with an animated white triangle
    needle (`13.90–18.70 s`, held across a cut).
  - **#15:** `FAILURE` proximity meter (`10.03–14.77 s`), a rounded horizontal bar filling left to right green →
    yellow → orange → red. It **scales up with the `0.4 s` punch-in** at `13.4–13.8 s`.
- **Frequency:** 3 Shorts.
- **Motion:** "smoothly easing" needle (#4); fill over about 4.7 s (#15).
- **Anchoring:** screen-fixed (#4, #5); parented to the zoom (#15). 2D.
- **Build class:** (a).
- **TOB:**
  - a square-ended bar meter with a graphite track and a red fill (no rainbow gradient);
  - or a three-segment meter labelled WARRIORS / SPARTANS / LEGENDS with a chalk needle;
  - labels in Inter;
  - for difficulty, effort or "how close to failure".
- **TOB formats:** LB, TB, MB, SF, QZ.

### D3. Timer / stopwatch / clock

- **Where:**
  - **#9:** a glowing circular stopwatch ring counting `20 → 25` **behind the forearm** (`21.3–22.3 s`, matte
    occludes the ring's right edge).
  - **#12:** a large white tabular digital countdown `14:58 → 14:42` (`~240 px`, about 6× speed,
    `36.30–39.20 s`).
  - **#15:**
    - a dark translucent circular widget with a thin cyan → purple → magenta arc, `0:08 → 0:10`
      (`40.9–43.07 s`);
    - a thin white `TENSION EXPOSURE` clock dial with four ticks and sweeping hands (`45.00–48.30 s`, whoosh
      `45.05 s`).
- **Frequency:** 3 Shorts, 4 instances.
- **Motion:** counting or sweeping in real time or sped up. In/out timing is not recorded.
- **Anchoring:** screen-fixed (#12, #15); behind a body part with a matte (#9). 2D.
- **Build class:** (a), (b) for #9.
- **TOB:** a JetBrains Mono hold timer (`0:12`) in a square onyx tag, or a thin chalk ring with a red progress
  arc. The key calisthenics HUD for holds (planche, L-sit, handstand) and EMOM classes.
- **TOB formats:** TB, QZ, CA, SF, LB.

### D4. Instant-replay viewfinder HUD

- **Where:** #2, `118.17–120.57 s`:
  - full-frame white corner brackets;
  - a red blinking dot with `REC`;
  - a running 60 fps timecode (`00:00:09:16 → 00:00:11:24`);
  - `4K HD / FPS 60`;
  - an `INSTANT REPLAY` header (`y ≈ 302–378 px`).

  Under it, a `~1.7×` digital crop of the previous shot at 1× speed. The floor spotlight (F3) is kept.
- **Frequency:** 1 Short.
- **Motion:** cut in and out. The dot blinks.
- **Anchoring:** screen-fixed. 2D.
- **Build class:** (a) + (f).
- **TOB:** chalk corner brackets, a red `REC` dot as the one accent, a JetBrains Mono timecode and a Bebas
  `REPLAY`. For form-check replays of a rep.
- **TOB formats:** TB, MB, AI, QZ.

---

## E. Body: anatomy, highlights, mattes

### E1. Skin-blended anatomy overlay (striated illustration on the body)

- **Where:**

  | Short | Use |
  |---|---|
  | #3 | Full back (`12.00–14.30 s`, fades in). Mid-back (`31.40–32.30 s`, fades in and out). Lats dissolving to mid-traps and rhomboids (`43.90–45.00 → 45.50–46.70 s`). |
  | #9 | Back (`8.40–11.50 s`). Forearm with glowing blue tendons/veins (`20.60–22.30 s`). Forearm with amber biceps/brachialis (`39.50–41.63 s`). Desk forearm (`43.53–46.10 s`). Anterior forearm (`56.40–58.67 s`). |
  | #11 | Six-pack, fading in during the `+71.1%` push-in (`1.00–3.50 s`). Sequential 3-colour core map, red abs → orange-yellow obliques → green serratus (`42.50–46.63 s`). |
  | #21 | Quads (`18.93–21.57 s`); the lateral and medial heads dim to grey-blue at `~20.8 s` so only the rectus femoris stays lit. 4-head quads (`32.23–34.40 s`). |
- **Frequency:** 4 Shorts, 13 instances.
- **Look:** a high-detail striated medical illustration in red-orange, multiply- or luminance-blended so skin
  shading shows through. It is clipped at clothing edges (#21, at the shorts hem).
- **Motion:** fade in, dissolve between muscle groups and dim the non-target heads. Durations as listed; easing
  is not recorded.
- **Anchoring:** **body-tracked with mesh or puppet warping** on moving skin (#3 flags true non-rigid warping as
  the hardest part). Clipped to a body matte.
- **Build class:** (e) + (b).
- **TOB:**
  - the target muscle in Triple Red multiplied on the skin;
  - assisting muscles in chalk at low opacity;
  - a soft edge and an optional red glow;
  - **never on female coaches or in Ladies Only reels** (use E3).
- **TOB formats:** TB, MB, SF, LB.

### E2. Muscle glow (feathered colour highlight on the body)

- **Where:**

  | Short | Use |
  |---|---|
  | #3 | Biceps (`5.10–6.27 s`), rear delt (`6.27–8.10 s`), sequential biceps → rear delt (`8.7–10.9 s`), `26.70–27.67 s`, `28.0–28.8 s`, `42.4–43.1 s`. |
  | #9 | Extensor (`64.50–65.30 s`), brachioradialis (`73.50–75.70`, `76.00–77.40 s`). |
  | #11 | Torso red-orange fill through a torso-only matte (`17.50–18.53 s`). |
  | #13 | Side then rear delts, orange to red (`4.00–5.43 s`); on a cut-out (`25.10–26.87 s`). |
  | #15 | Biceps at `12.00–14.77`, `18.60–19.77`, `38.6–43.07 s`. |
  | #19 | 9 shots with a colour code: **red = target rear delt, orange = competing traps** (switches at `~5.9 s` and `~27.9 s`). |
  | #21 | **Gesture-triggered** quads as the palms hover over the thighs (`1.13–2.93 s`, SFX `1.08 s`). |
  | #17 | On **still archival photos**: quads/delts (`4.20–5.70 s`), glutes (`24.30–25.80 s`), pecs then biceps (`73.10–75.50 s`), glutes (`114.70–117.50 s`). |
- **Frequency:** 8 Shorts, about 30 instances.
- **Motion:** ignites, often on an SFX; dissolves between muscles. Durations as listed.
- **Anchoring:** body-tracked on video; screen-fixed on stills (#17). 2D. Feathered.
- **Build class:** (e), (a) on stills.
- **TOB:**
  - Triple Red multiply with a soft red glow on the target;
  - chalk at low opacity for "competing" muscles (replacing Jeff's orange);
  - the spec's MediaPipe-region tracker;
  - same female-coach and Ladies Only exception (use E3).
- **TOB formats:** TB, MB, SF, LB, QZ.

### E3. Anatomy diagram card / separate anatomy figure

- **Where:**
  - **#12:**
    - deficit push-up card (`5.57–9.00 s`);
    - posterior back card with a purple teres major and a double-outlined pointer arrow (`19.60–24.93 s`);
    - `PULLOVER` vs `ROW` stacked cards (`39.20–43.60 s`);
    - side-by-side calf cards, left at `~64.5 s`, right at `~65.7 s`;
    - 3D skull and neck (`71.17–75.37 s`, held across 2 punch cuts);
    - quad card (`81.90–86.20 s`).
  - **#21:** a white stretch/squeeze card with an animated rectus femoris (`26.23–28.87 s`, the loudest pop at
    `26.23 s`); a 4-panel labelled quad grid (`32.50–34.40 s`).
  - **#13:** anatomical `FRONT / SIDE / REAR` shoulder icons inside the charts.
  - **#6:** front and back silhouettes in the calendar.
  - **#16:** a 3D silver mannequin (`16.90–18.00 s`).
  - **#8:** a 3D protein-ribbon card that scales in `46.50–46.87 s` and out `54.13–54.23 s`.
- **Frequency:** 6 Shorts, about 14 instances.
- **Motion:** pops with SFX; scale in `0.37 s` and out `0.1 s` (#8); panels highlight one by one (#21).
- **Anchoring:** screen-fixed, in the lower-centre "graphic zone" (`y ≈ 950–1720 px` in #12). Persists across
  punch cuts (#12). 2D, or 3D for the skull and mannequin.
- **Build class:** (a), (c) for the 3D ones.
- **TOB:** the spec's TOB anatomy figure:
  - a graphite body with a chalk outline;
  - the target in red, assisting muscles in chalk at reduced opacity;
  - Arabic and English labels from the fixed muscle list;
  - **the mandatory path for female coaches and Ladies Only**.
- **TOB formats:** TB, MB, SF, QZ, LB, LO.

### E4. X-ray reveal

- **Where:**
  - **#3:** a translucent glowing cyan arm skeleton (humerus, radius, ulna, hand bones) with glowing pink elbow
    lock rings on both locked arms (`24.50–25.17 s`, on "WITH LOCKED ARMS").
  - **#4:** a cyan-white X-ray cutaway inside the black gym bag showing the gear inside (`0.87–2.67 s`). It fires
    on a `0.23 s` `+32.4%` punch-in with a whoosh at `0.86 s`, feathered-masked inside the bag contour.
- **Frequency:** 2 Shorts.
- **Motion:** on with the punch-in (#4). Other timings are not recorded.
- **Anchoring:** arm-tracked (#3); object-masked and tracked to the bag (#4).
- **Build class:** (e) for #3; (d) + (b) for #4.
- **TOB:** chalk line-art bones over a limb darkened toward onyx, with red joint rings for "locked elbows" in
  planche, handstand and straight-arm work. A red-glow X-ray of a TOB kit bag for CA and LG.
- **TOB formats:** TB, SF, MB.

### E5. Full-body tint flash (answer / win flash)

- **Where:**

  | Short | Flashes |
  |---|---|
  | #1 | Lime-green, luminance-preserving, ding-synced: `32.10–32.80`, `33.10–33.60`, `34.04–34.60 s`. |
  | #2 | "Hulk" green, 3 flashes with loud SFX: `79.77–80.43 s` (21 frames), `117.43–118.00 s` (18 frames), `143.43–144.13 s` (22 frames). |
  | #8 | 9 flashes: 8 green of 6–7 frames (`~0.2 s`) and 1 crimson of 22 frames (`0.70 s`, wrong answer, `33.27–33.97 s`). Jeff's foreground hand stays untinted; a held plate is included in the matte. |
  | #12 | 17 flashes, 13 green and 4 red (`~0.1–0.4 s`). One carries across the `61.57 s` punch-in cut. |
  | #11 | A sustained red-orange full-body tint with a rising arrow (`37.20–40.53 s`). |
- **Frequency:** 5 Shorts, about 33 instances.
- **Motion:** instant on and off.
  - Correct: `0.2 s` (#8) to `0.7 s` (#2).
  - Wrong: 3× longer (`0.70 s`, #8).
  - Always on a ding or hit.
- **Anchoring:** per-frame person matte. The tint stays inside the person, sparing the background and the host.
- **Build class:** (b).
- **TOB:**
  - correct or active: a Triple Red colour/multiply tint at about 50 %, 0.2 s, with a ding;
  - wrong: a desaturate-to-mono or onyx flash for 0.7 s, with a buzz.

  No green.
- **TOB formats:** QZ, AI, MB, TB.

### E6. Silhouette outline glow (body contour stroke)

- **Where:**
  - **#1:** crisp glowing red contour strokes trace contestants #4 and #5 head to toe, with red `?` marks
    (`13.10–13.63 s`, during a `+18.7%` push-in).
  - **#21:** a tight glowing orange-gold aura outline around Jeff's crouching silhouette during a slow-motion hold
    (`47.95–49.25 s`), with the gold `#1` medal.
  - **#13:** static freeze cut-outs with an electric-blue outer glow (`33.10–46.03 s`) and a crimson one
    (`49.70–52.60 s`).
- **Frequency:** 3 Shorts, 4 instances.
- **Motion:** on with the reveal. Durations `0.5–13 s`.
- **Anchoring:** per-frame matte; the dilated matte minus the matte (#1 rebuild note).
- **Build class:** (b).
- **TOB:** a red 6–10 px outline with a soft red glow on the hero rep, the athlete reveal or the LEGENDS move.
- **TOB formats:** TB, AI, TR, QZ, LB.

### E7. Person cut-out sticker (floating cut-out, incl. puppet rig)

- **Where:**
  - **#13:**
    - a shirtless back-double-biceps cut-out slides up from the bottom (`1.80–2.20 s`);
    - a front cut-out slides up (`25.10–25.60 s`);
    - freeze-frame cut-outs of Will and Jeff with the press arms float over darkened, blurred live plates
      (`33.10–46.03`, `50.00–52.60 s`).
  - **#5:** torso cut-outs plotted on the bar chart; circular yellow-halo head avatars converging on the map
    (`6.40–7.53 s`); cut-out thumbnails in the table.
  - **#2:** headshot cut-outs in the scoreboard.
  - **#17:** a 2D puppet-rigged B&W cut-out of Hackenschmidt with a `~3–4 px` black outline (from `6.2 s`). The
    articulated right arm presses a globe barbell over `6.2–8.2 s` and holds to `11.1 s`, labelled
    `(RECREATION)`.
- **Frequency:** 4 Shorts.
- **Motion:** slide up `0.4–0.5 s` (#13); a 2 s limb rotation (#17).
- **Anchoring:** screen-fixed. The cut-out comes from a freeze frame or a still. 2D.
- **Build class:** (b) (cut-out from the footage), (a) once extracted.
- **TOB:** a freeze cut-out of the coach with a chalk 3–4 px outline or a red glow. It slides up with TOB enter
  and sits on a chart value or beside an anatomy figure. A puppet-rigged limb can show a hold progression.
- **TOB formats:** TB, SF, MB, TR, AI, LB.

### E8. Presenter keyed over a graphic canvas (background replacement)

- **Where:**
  - **#5:** in the hook (`0.00–5.23 s`), Jeff is cut out of his grey studio wall and composited onto a dark smoky
    textured backdrop. The IG cards sit behind his head.
  - **#17:** across the whole `143.79 s`, Jeff is keyed over a `#141414` graph-paper canvas. He starts centred,
    then **scales down and glides to the bottom-left** at `1.93 s` (`x ≈ 0–380`, `y ≈ 1340–1920 px`). Captions
    sit on top of his forehead.
- **Frequency:** 2 Shorts.
- **Motion:** shrink to a corner at `1.93 s`. The duration is not recorded.
- **Anchoring:** screen-fixed. A matte for the whole runtime.
- **Build class:** (b).
- **TOB:** the coach keyed over an onyx canvas with a 1 px graphite grid, anchored bottom-left, with the graphics
  behind. For explainer reels shot on a plain wall.
- **TOB formats:** SF, LB, MB, TB, CA.

### E9. Freeze-frame alignment laser

- **Where:**
  - **#11:** in Shot #13, a true instructional **freeze** (`34.23–36.47 s`, `2.24 s`; pop SFX at `34.28 s`). A
    glowing green straight line fades in along the thigh, knee and hip (`34.50–36.40 s`, "STRAIGHT KNEES AND
    STRAIGHT HIPS"); the shot then unfreezes. Related: the vertical green plumb line plus a white swing line
    showing the torso off-axis (`18.53–20.83 s`, not frozen).
  - **#4:** a `1.17 s` freeze (`17.55–18.72 s`) after a `0.23 s` punch-in, carrying the knee aura (G5).
- **Frequency:** 2 Shorts.
- **Motion:** the freeze holds `1.2–2.2 s`; the line fades in.
- **Anchoring:** drawn on the frozen frame, so no tracking is needed. 2D.
- **Build class:** (f) + (a).
- **TOB:** the spec's "freeze-frame callout with alignment line":
  - a chalk body line (hollow body, planche line) with a red deviation marker and angle in JetBrains Mono;
  - a shutter SFX.
- **TOB formats:** TB, MB, LB, QZ, LO.

---

## F. Lines and vectors

### F1. Tracked ROM laser / arc / angle vector

- **Where:**

  | Short | Use |
  |---|---|
  | #3 | Vertical neon-green laser with a white-cored tracking node locked to the weight-plate hub (`3.60–6.27 s`), with white elbow rings (`4.20–5.10 s`). Short laser (`33.50–39.80 s`). Tall green upward arrow (`41.30–43.10 s`). Curved green arc with a tracking dot following the lever arm (`46.70–49.10 s`). |
  | #11 | Fixed vertical green plumb laser from bar to floor, plus a white line following the swinging torso (`18.53–20.83 s`). |
  | #19 | Red linear double-headed ROM arrow (`7.1–8.9 s`). U-shaped **red-yellow-green tension-gradient arc** under the fly path (`12.60–14.13 s`, revealed by a `0.64 s` pull-out), inverted on the lying fly (`17.90–22.00 s`). Glowing white `~270°` sweep arc passing **in front of the chest and behind the back** (`47.87–53.17 s`). |
  | #21 | Cyan-white hip-lock vector with a yellow-green 90° pie wedge (`~22.20–28.87 s`, whoosh `22.04 s`). L-shaped knee-angle vector (`~36.00–38.30 s`, whoosh `35.89 s`). |
  | #8 | Translucent lime-green ROM wedge inside a quiz PiP (`41.73–45.90 s`). |
  | #13 | Two vertical glowing orange force lines rising from the front delts, ending on the delt contour (`23.70–24.50 s`, ding `23.75 s`). |
- **Frequency:** 6 Shorts, about 14 instances.
- **Motion:** draw on, often with a whoosh. Durations `0.8–6.3 s`. Easing is not recorded.
- **Anchoring:**
  - tracked to equipment (plate hub, lever arm) or to joints (hip, knee);
  - partly occluded by the body via a matte (#19 arcs, #13 lines).
- **Build class:** (d) when equipment-tracked, (e) when joint-tracked, (b) when partly behind the body.
- **TOB:**
  - a chalk line at a 3.2 stroke with the key segment or end-point red;
  - a red glow allowed;
  - angles in JetBrains Mono;
  - a tension arc as graphite → red opacity, not a rainbow.
- **TOB formats:** TB, SF, MB, LB, QZ.

### F2. Animated vector arrows (chevrons, double-line, pointer)

- **Where:**

  | Short | Use |
  |---|---|
  | #3 | White double-chevron animating horizontally (`6.27–8.10 s`). Glowing white double-line arrow entering from the top-left during the `0.5 s` punch-in (`29.0–29.5 s`). |
  | #11 | Glowing white double-chevron rising under the glutes (`38.9–40.53 s`). |
  | #13 | Dual white downward triple-chevrons over the delts (`2.20–4.30 s`). |
  | #16 | White double-line up-arrow (`41.30–42.33 s`); white down-arrow in a chart. |
  | #19 | Curved white **dashed** stretch arrows **wrapping behind** the back (`35.63–37.57`, `42.13–46.37 s`). |
  | #1 | Solid red down-arrow above contestant #4 (`28.40–31.00 s`). Cyan double-headed span arrow passing **behind** #1–#3 (`20.62–22.90 s`). |
  | #20 | Curved white arrow under `BRAD`. |
  | #12 | Double-outlined pointer arrow in the anatomy card. |
- **Frequency:** 8 Shorts, about 13 instances.
- **Motion:** "animating" or "rising". Durations `0.3–4 s`.
- **Anchoring:** mostly screen-fixed; behind the body with a matte in #1 and #19. 2D.
- **Build class:** (a), (b) when behind the body.
- **TOB:** chalk chevrons or a double-line arrow with square caps at a 3.2 stroke. Red only when it is the frame's
  single accent.
- **TOB formats:** TB, MB, SF, QZ, LB, TR, AI.

### F3. Floor-plane graphic (spotlight / runway)

- **Where:**
  - **#2:** a feathered crimson radial glow on the rubber floor under Larry's sneakers, without tinting the shoes
    (`114.0–116.0 s`; kept in the replay at `118.2–119.8 s`).
  - **#9:** a perspective red-to-grey runway strip rolls out along the floor beneath the walking feet, with the
    legs matted in front (`25.30–26.37 s`).
- **Frequency:** 2 Shorts.
- **Motion:** the runway "rolls out". Other timings are not recorded.
- **Anchoring:** floor-planar, with a person matte in front.
- **Build class:** (d) + (b).
- **TOB:** a red floor ring under the hands in a handstand or planche base (a "fault spot"), or a red runway for
  walking drills, with legs or hands matted in front.
- **TOB formats:** TB, AI, QZ.

---

## G. Scene-tracked callouts and object effects

### G1. Tracked architectural / surface callout

- **Where:**
  - **#10:** 24 callouts:
    - 9 Light Side (`13.97–23.27 s`), 9 Dark Side (`29.80–42.00 s`) and 4 lab devices (`44.70–47.97 s`);
    - bold condensed white ALL-CAPS machine names with real brand vector logos, corner-pinned or 3D-camera-
      tracked onto soffits, walls, floors and **two perpendicular faces** of the deadlift platform
      (`15.80–16.73 s`);
    - occluded by foreground machine uprights (`35.37–37.03 s`);
    - tracked through a whip-pan's slowdown (`39.1–40.4 s`).
  - **#11:** a yellow-and-black `! WARNING` triangle corner-pinned flat on the bench pad, its top edge occluded by
    the shorts (`5.80–6.40 s`, ding at `5.89 s`).
  - **#14:** `59 GRAMS OF PROTEIN` lying on the tabletop (`18.20–19.63 s`).

  See C1 for the wall-pinned papers (#16, #18).
- **Frequency:** 3 Shorts (5 with C1's wall papers), about 26 instances.
- **Motion:** not recorded. The tracking holds through camera moves.
- **Anchoring:** planar or 3D-camera-tracked. A machine or person matte in front (#10, #11).
- **Build class:** (d), plus (b) for occlusion.
- **TOB:**
  - chalk Bebas zone or equipment names pinned to the gym's walls, floors and rigs (`RINGS`, `PARALLETTES`,
    `LADIES ONLY ZONE`) with a red underline;
  - **no other brands' logos** (README ban);
  - a `CAUTION` triangle in red and onyx, not yellow.
- **TOB formats:** CA, TB, LG, LO.

### G2. World-tracked item tags (price / weight pills)

- **Where:** #7. Frosted rounded price pills plus bold italic white weight labels, tracked rigidly to the counter
  during lateral slider pans:
  - 5 at `12.83–16.47 s`;
  - 7 at `22.90–27.67 s`;
  - 5 at `53.07–55.27 s` (the last one appears as the hand sets a ramekin down).
- **Frequency:** 1 Short, 17 tag pairs.
- **Motion:** appear per item. Timing is not recorded.
- **Anchoring:** planar-tracked across about 3.5 s pans.
- **Build class:** (d).
- **TOB:** square chalk tags with JetBrains Mono values tracked over kit: band resistance, bar height, ring
  height, kg.
- **TOB formats:** TB, CA, LG.

### G3. Doorway / edge neon line trace

- **Where:** #10. A glowing mint-green line draws around the left doorway with `DARK SIDE` (`8.10–9.97 s`); a
  white line draws around the right doorway with `LIGHT SIDE` (`10.10–11.90 s`).
- **Frequency:** 1 Short, 2 instances.
- **Motion:** the line draws around the frame perimeter. Speed is not recorded.
- **Anchoring:** planar-tracked during a continuous gimbal pan.
- **Build class:** (d).
- **TOB:** a red line drawing around a TOB room or door (a new branch, the Ladies Only room) with a Bebas zone
  label.
- **TOB formats:** CA, LO, LG.

### G4. 3D contour wireframe on real hardware

- **Where:** #10, `44.70–48.00 s`. Fine glowing mint-green edge lines trace the exact contours of 4 real devices
  (DXA, exam chair plus ultrasound cart, InBody, EMG kit), `~0.7–1.0 s` each, on gimbal push-ins with real
  parallax. A floating two-line title goes with each.
- **Frequency:** 1 Short, 4 instances.
- **Motion:** about 1 s per device. Draw-on style is not recorded.
- **Anchoring:** 3D-camera-tracked or rotoscoped onto moving shots.
- **Build class:** (d).
- **TOB:** red edge-line traces of the rig (bars, rings, parallettes) with a Bebas label.
- **TOB formats:** CA, LG, TB.

### G5. Object glow / object outline highlight

- **Where:**

  | Short | Use |
  |---|---|
  | #14 | Glowing periwinkle-blue contour outlines on 7 foods as they are named (`11.1–16.8 s`, about 0.7–1.2 s each). The fish-oil bottle outline is **tracked while lifted and tilted**. Banana at `29.13–30.20 s`. |
  | #16 | Escalating golden can glow on "One? / Ten? / A hundred?": 1 handheld can (`2.5–3.1 s`), the top 10 (`3.4–3.8 s`), all 100 (`3.97–4.43 s`), each on a digital move. Twinkling cans (`4.50–6.93 s`). Handheld can glow (`38.20–41.23 s`). All tub cans tint pink-red (`53.93–54.23 s`). |
  | #4 | Cyan emissive tint on the hanging 45 lb plate, chain excluded (`14.03–14.81 s`). Crimson knee aura with lightning veins in the freeze (`17.15–18.72 s`). Stepped red weight-stack scan, `10 steps/s`, 18 steps (`35.95–37.74 s`). |
  | #10 | The embossed logo on the plate glows (`23.40–24.50 s`), then on the dumbbell (`25.80–26.37 s`). |
  | #9 | Golden glowing preacher pad (`73.50–75.70 s`). |
  | #11 | Neon-green bench highlights (`17.50–18.53 s`, `34.00–34.23 s`). |
  | #13 | Cyan glow pulses on the EMG electrodes in both split panels (`9.00–10.13 s`). |
- **Frequency:** 7 Shorts, about 25 instances.
- **Motion:** on with the spoken word; stepped scans; pulses. Durations as listed.
- **Anchoring:** object roto or mask, tracked when the object moves.
- **Build class:** (d) + (b) (object mattes).
- **TOB:**
  - a red glow or outline on the bar, rings, parallettes or band;
  - the escalation pattern ("1 / 10 / 100" → `1 REP / 10 REPS / 100 REPS`);
  - a stepped red scan for counting reps;
  - **no lightning or particles** (README ban).
- **TOB formats:** TB, CA, SF, MB, LG.

### G6. Prop multiplication and stop-motion build

- **Where:**
  - **#16:**
    - a 100-can pyramid builds row by row in `0.00–0.55 s`; the apex can drops in mid-air at `0.37 s`;
    - one bathtub becomes three behind the matted Jeff (`52.53 s`; the third settles in `52.73–52.97 s`).
  - **#4:**
    - stop-motion pop-ons of the gym pin and plate (`37.84`, `38.14 s`);
    - 3 overhead flat-lay pop-ins (`39.28`, `40.67`, `42.78 s`), each with a `~0.53 s` damped camera shake on
      the footage layer only (see J9).
- **Frequency:** 2 Shorts.
- **Motion:** row cadence about 0.1 s (#16); pop plus shake `0.53 s` (#4).
- **Anchoring:** locked plate with masked frames. A person matte for the multiplication.
- **Build class:** (f) + (b).
- **TOB:** stacking plates or bars that multiply ("how many push-ups is that"); a stop-motion flat-lay of the TOB
  kit (grips, bands, chalk).
- **TOB formats:** SF, CA, LG, MB.

---

## H. Picture-in-picture, layouts and collages

### H1. Circular PiP reaction bubble

- **Where:** #1, `6.83–34.60 s`, in Shots #4, #6, #8, #10 and #11:
  - a soft-shadowed circular cut-out, `~390 px`, no border, bottom-right (`x ≈ 800`, `y ≈ 1580 px`);
  - **6 internal PiP-only cuts** (`15.33`, `16.60`, `18.00`, `19.80`, `32.80`, `33.60 s`) while the main lineup
    plate never cuts.
- **Frequency:** 1 Short.
- **Motion:** cut in; hard internal cuts.
- **Anchoring:** screen-fixed. 2D.
- **Build class:** (a) + (f).
- **TOB:** **a square PiP** (spec) with a chalk 2 px border, bottom-right above the app's UI zone, for the coach's
  or a member's reaction.
- **TOB formats:** QZ, AI, MB, TR.

### H2. Framed clue PiP (video / graphic inset)

- **Where:**
  - **#8:** thin grey-bordered lower-middle video PiPs (`y ≈ 840–1360 px`):
    - `17.70–21.70 s`;
    - `29.75–33.25 s`, shrinks/fades out `33.1–33.25 s`;
    - `41.73–45.90 s`, with a ROM wedge.
    - Plus a redacted thumbnail PiP (`26.60–29.50 s`).
  - **#12:** bordered video PiPs (`45.67–48.43`, `59.40–61.57 s`).
  - **#11:** a white-framed archival PiP scaling in over a blurred copy of the previous canvas (`31.33–31.70 s`,
    SFX `31.28 s`).
  - **#6:** the 2024 → 2025 photo inset (see C7).
- **Frequency:** 4 Shorts, 7 instances.
- **Motion:** scale in `0.37 s` (#11); out `0.15 s` (#8).
- **Anchoring:** screen-fixed, in a reserved graphic zone below the captions. 2D.
- **Build class:** (a).
- **TOB:** a square chalk-bordered clip card in the lower centre with TOB enter. It shows the move in question or
  a lower-level progression.
- **TOB formats:** QZ, TB, MB, SF, LB, AI.

### H3. Blur-to-sharp mystery reveal

- **Where:**

  | Short | Use |
  |---|---|
  | #2 | Three blurred numbered preview cards pop at `5.1`, `5.7` and `6.3 s`. Card 1 unblurs and scales `~1.2×` at `10.1 s`; 2 and 3 stay blurred. |
  | #6 | Blurred tier card with a `?` (`0.10–1.17 s`). |
  | #18 | Blurred placeholder thumbnails on the tier board. |
  | #19 | Blurred final-board thumbnails on the tier board. |
  | #17 | 4 blurred portraits snap sharp on the athlete's name (`39.0`, `47.9`, `108.4`, `123.0 s`). |
  | #11 | Row unlocks in the ladder (A4). |
- **Frequency:** 6 Shorts.
- **Motion:** 0.6 s pop stagger (#2); the snap duration is not recorded.
- **Anchoring:** screen-fixed. 2D.
- **Build class:** (a).
- **TOB:** a Gaussian blur from about 8 px to 0, which matches TOB's enter. Teases the level, the athlete or the
  "after" photo.
- **TOB formats:** QZ, LB, TR, AI, CA, LG.

### H4. Split-screen stack (top/bottom, multi-panel, clone)

- **Where:**

  | Short | Use |
  |---|---|
  | #2 | Top/bottom studio physique splits (`2.43–3.90`, `23.33–28.67 s`), caption on the seam at `y ≈ 960 px`. |
  | #5 | 2-up gym split (`7.53–8.67 s`), caption on the seam. |
  | #13 | Four 2-panel splits (`7.63–10.17`, `14.03–19.47`, `30.97–33.10`, `46.03–48.23 s`), caption on the seam. |
  | #20 | 3-panel DEXA split (`10.50–12.83 s`). |
  | #17 | 6 multi-panel training-video stacks sliding in from the right, behind Jeff (`75.5–143.79 s`). |
  | #15 | Dual portrait cards on a plexus canvas (`28.27–37.57 s`): equal, then the left card scales forward, then a scale and z-order swap at `33.7–34.5 s`. |
  | #3 | **Two-Jeff clone composite** on a locked plate split at the dark wall seam (`0.00–4.40`, `51.20–53.57 s`). |
- **Frequency:** 7 Shorts, about 17 instances.
- **Motion:** slide-in (#17); 0.8 s scale/z swap (#15); hard cut for the rest.
- **Anchoring:** screen-fixed layout. No matte (the clone uses a seam, not a roto).
- **Build class:** (f), plus (a) for borders and labels.
- **TOB:** a chalk 2 px seam with the caption on the seam (Jeff's habit) and Bebas labels (`WRONG` / `RIGHT`,
  `COACH` / `MEMBER`, `WARRIORS` / `LEGENDS`). Clone composites of the same coach doing two levels.
- **TOB formats:** TB, MB, TR, AI, QZ, LB, SF.

### H5. Photo grid / video wall

- **Where:**
  - **#20:** a 2×2 family-photo collage on black with white crosshairs. Photos pop every **5–6 frames** at
    `2.77`, `2.97`, `3.13`, `3.33 s`.
  - **#15:** a 2×5 numbered wall of thin-bordered looping clips, `1`–`10`, popping left to right **behind** the
    rotoscoped Jeff:
    - top row `48.8–49.7 s`;
    - bottom row `50.1–51.7 s`;
    - ding/pop SFX at `49.60`, `50.67`, `51.11`, `51.50 s`.
  - **#17:** the 13-decade opening grid (see A3).
- **Frequency:** 3 Shorts.
- **Motion:** 0.17–0.2 s cadence (#20); about 0.2–0.4 s per tile (#15).
- **Anchoring:** screen-fixed. Matte in front for #15.
- **Build class:** (a), (b) for #15.
- **TOB:** a square grid of member clips with JetBrains Mono numerals. Proof of community or of reps.
- **TOB formats:** TR, LG, CA, LO, AI.

### H6. Graphic canvas background

- **Where:**
  - **#17:** a `#141414` graph-paper grid canvas for the whole Short;
  - **#7:** a dark charcoal square grid behind the UI cards, map and summary;
  - **#15:** an animated plexus constellation canvas (`28.27–37.57 s`);
  - **#5:** a dark smoky textured backdrop (hook, transformation card).
- **Frequency:** 4 Shorts.
- **Motion:** plexus animates (#15). Others are static.
- **Anchoring:** screen-fixed. 2D.
- **Build class:** (a).
- **TOB:** onyx with a 1 px graphite grid. **No plexus or smoke** (particles and gradients are off-brand).
- **TOB formats:** SF, LB, MB, CA, LG.

### H7. Blurred letterbox fill (16:9 in 9:16) / blurred-plate backing

- **Where:**
  - **#7:** 6 shots (#10, #18, #24, #27, #34, #35): a 16:9 band (`y ≈ 656–1264 px`) over a scaled, blurred copy
    of the frame.
  - **#20:** `54.47–56.27 s`.
  - **#11:** blurred canvas behind the PiP (`31.33 s`).
  - **#13:** darkened, blurred live plate behind the cut-outs and charts (`33.10–46.03`, `49.70–52.60 s`).
- **Frequency:** 4 Shorts.
- **Motion:** static. The blur appears on the cut.
- **Anchoring:** screen-fixed.
- **Build class:** (f).
- **TOB:** for horizontal phone or competition clips. Darken the blurred fill toward onyx at about 60 %. Never
  crop a face to 16:9.
- **TOB formats:** AI, TR, MB, SF.

### H8. Flat-lay ingredient cut-outs and prop stickers

- **Where:**
  - **#14:** marble flat-lay collages. Real overhead photo cut-outs slide or pop in with condensed black labels
    beneath; spoken captions are hidden during the collage.
    - Meal 1 (`5.83–8.53 s`): `Egg whites` and `Mushrooms` at `5.83 s`, `Onions` sliding from the right at
      `6.20 s`, `Spinach` at `6.95 s`, `Turkey bacon` at `7.75 s`.
    - Meal 2 (`22.53–26.53 s`): 6 items at about 0.65 s intervals.
    - Also:
      - circular meal thumbnails (`2.27 s`);
      - a salad cut-out card on white (`21.53–22.53 s`);
      - a dressing-bottle cut-out **rising from behind Jeff's shoulder** with a matte (`26.60–27.93 s`).
  - **#12:** PNG stickers:
    - a `40g` scoop (`11.40–15.00 s`);
    - a kiwi (`~30.8 s`) and an orange (`~31.7 s`), both **held across the `32.37 s` punch-in cut**.
- **Frequency:** 2 Shorts, about 17 instances.
- **Motion:** slide or pop at about 0.4–0.8 s intervals. Easing is not recorded.
- **Anchoring:** screen-fixed. Matte for the bottle.
- **Build class:** (a), (b) for the bottle.
- **TOB:** a chalk plate with TOB kit or food cut-outs dropping in with Bebas and Cairo labels ("what to bring to
  your first class", "athlete meal"). A quiz sticker as a visual clue.
- **TOB formats:** CA, SF, LG, QZ, LO.

### H9. 2.5D / 3D map infographic

- **Where:**
  - **#5:** a 2.5D North America flight map (`6.40–7.53 s`) with matte dark polygons and a blue relief ocean. It
    pushes in `+19.9%` while two glowing yellow-halo head avatars converge on a destination dot. It enters on a
    white flash (I1).
  - **#7:** a textured 3D North America relief map **pitches back into an isometric plane** (`36.13–40.40 s`):
    4 gym logos pop up on blue pins, with stylised cloud wisps and a `$10/month = $0.33/day` equation.
- **Frequency:** 2 Shorts.
- **Motion:** push-in `+19.9%` (#5); pitch-back (#7). Durations as listed.
- **Anchoring:** screen-fixed. A 2.5D or 3D camera inside the graphic.
- **Build class:** (c), (a) for #5's flat map.
- **TOB:** a graphite Greater Cairo map with red pins for the CFC and New Cairo branches, and a JetBrains Mono
  distance or time.
- **TOB formats:** CA, LG, LO.

---

## I. 3D objects and FX sprites

### I1. 3D lightbulb (idea reveal → white flash)

- **Where:** #5, `5.40–6.23 s`. A glowing 3D yellow bulb **rises from behind Jeff's rotoscoped head**, glows,
  then flares into a full-frame white flash (`6.17–6.43 s`, `~0.27 s`) that opens the map.
- **Frequency:** 1 Short.
- **Motion:** rise, then flare `0.27 s`.
- **Anchoring:** behind the head with a matte. 3D.
- **Build class:** (c) + (b).
- **TOB:** a chalk-glass bulb with a red filament glow rising behind the coach's head on a "here's the science"
  beat. The flash goes to chalk `#F4F4F4` over 0.2–0.3 s.
- **TOB formats:** SF, MB, TB.

### I2. 3D hologram projection

- **Where:** #2, `19.60–20.87 s`. A glowing neon-cyan light cone (screen/add blend) projects up from the digital
  scale's LCD, topped by a cyan `265lbs`. The handheld camera pushes in (`+43.3%`) and Jeff's finger crosses the
  beam (the card notes this needs real 3D tracking).
- **Frequency:** 1 Short.
- **Motion:** about 1.3 s, on a camera push.
- **Anchoring:** 3D-camera-tracked to the scale, with a hand matte.
- **Build class:** (c) + (d) + (b).
- **TOB:** a red light cone from a scale or phone with a JetBrains Mono kg readout. For weigh-in and
  transformation starts.
- **TOB formats:** TR, AI, LG.

### I3. 3D anatomy / 3D model card

- **Where:** #12, the 3D skull and neck with the sternocleidomastoid in yellow-orange (`71.17–75.37 s`); #16, the
  translucent 3D silver muscular mannequin (`16.90–18.00 s`); #8, the 3D protein-ribbon card (`46.50–54.23 s`).
- **Frequency:** 3 Shorts.
- **Motion:** pop in; scale in `0.37 s` and out `0.1 s` (#8).
- **Anchoring:** screen-fixed. 3D.
- **Build class:** (c).
- **TOB:** a graphite 3D mannequin with the red target muscle; an option for the separate anatomy figure (E3) in
  LO and female-coach reels.
- **TOB formats:** SF, TB, LO, QZ.

### I4. Particles and cartoon FX sprites

- **Where:**
  - **#3:** tumbling US dollar bills burst from behind the plate and **cross the cut** at `20.70 s`
    (`20.20–21.20 s`).
  - **#4:** an orange liquid splash from the mouth (`28.30–29.66 s`); red lightning veins on the knee aura
    (`17.15–18.72 s`).
- **Frequency:** 2 Shorts.
- **Motion:** burst about 1 s.
- **Anchoring:** screen-fixed, partly masked by the plate.
- **Build class:** (a)/(c).
- **TOB:** **do not use.** The README bans particles, and the spec's glow exception does not cover them. Replace
  with a clean red impact line or an object glow (G5).
- **TOB formats:** none.

---

## J. Footage manipulation

### J1. Digital punch-in / push-in / pull-out on a locked 4K plate

- **Where (live-action plates, 15 Shorts):**

  | Short | Moves |
  |---|---|
  | #1 | 6 moves, including a `0.3 s` `~+45%` punch-in (`35.20–35.47 s`) and a `0.5 s` zoom plus pan onto the reveal (`39.40–39.90 s`). |
  | #2 | `~1.7×` replay crop; reaction punch. |
  | #3 | `+54%` push-in (`0.00–4.40 s`); `0.5 s` `~1.5×` punch-in (`29.0–29.5 s`); `−44%` loop pull-out. |
  | #4 | 3 punch-ins of `0.23 s`, `+31–44%`, each on a whoosh. |
  | #6 | Opens at `1.58×`, then a jump-out; a `0.40 s` `+51.5%` zoom **over the graphic composite** (`42.83–43.23 s`). |
  | #8 | 8 hard punch-in cuts (`1.25–1.9×`); a `15.8 s` `~+25%` creep. |
  | #9 | `0.65 s` `~1.4×` push-in, scaling the title. |
  | #11 | `+71.1%` cubic S-curve (`0.00–2.10 s`); `−30%` jump-out; `−16.5%` loop pull-out. |
  | #12 | 4-frame `1.09×` snap at frame 0; 7 crops up to `~3.0×`. |
  | #14 | `+12.9%` zoom with keyframed pans. |
  | #15 | `+14.4%` push; `0.4 s` and `0.5 s` punch-ins on SFX. |
  | #16 | `0.33 / 0.30 / 0.37 s` escalating moves; `+47.2%`; `0.65 s` in, `0.40 s` out. |
  | #18 | `−27.8%` pull-out in `0.50 s` at frame 0. |
  | #19 | 6 push-ins of `+19–53%`. |
  | #21 | `0.20 s` `+22.9%` at frame 0; `+26.9%`. |

  Also on stills or graphics: #5 (map `+19.9%`) and #20 (Ken Burns `+11%`).
- **Frequency:** 15 Shorts, plus 2 on stills. Jeff's most universal device.
- **Motion:**
  - fast punch-ins take `0.2–0.65 s` and are "eased";
  - slow creeps take `2–16 s`;
  - many land on an SFX.
- **Anchoring:** the whole plate. Attached graphics are parented and scale with it (#6, #8, #9, #15).
- **Build class:** (f).
- **TOB:**
  - the spec's "digital punch-in camera": shoot 4K on a locked iPhone, punch 0.25–0.4 s with a calm ease and no
    overshoot;
  - parent body-attached graphics to the zoom;
  - keep screen-fixed graphics static.
- **TOB formats:** all 10.

### J2. Digital pan / reframe on a locked plate

- **Where:**
  - **#8:** two right-to-left pans at `~1.7×` from asker to answerer (`12.93–16.77`, `35.87–41.77 s`).
  - **#14:** `0.23 s` keyframed pans along the breakfast spread (`12.53–12.77`, `14.67–14.90 s`).
  - **#16:** pan-left to the top 10 cans (`3.17–3.43 s`); pan-right `0.6 s` (`28.0–28.6 s`).
  - **#1:** reframes (`8.80–9.30 s`, `20.6–21.4 s`).
  - **#11:** pan from the bench pad to the face (`6.3–7.1 s`).
- **Frequency:** 5 Shorts.
- **Motion:** `0.23–0.6 s` fast pans; about 4–6 s slow slides.
- **Anchoring:** the whole plate.
- **Build class:** (f).
- **TOB:** in quiz two-shots, pan from the coach asking to the member answering. Scan along the rig.
- **TOB formats:** QZ, AI, CA, TB, LG.

### J3. Speed ramp / slow-motion hold

- **Where:**
  - **#2:** 4 rep-set ramps, `~4–6×` fast-forward dropping to `1×` for the final grinding reps (`36.5–48.7`,
    `56.1–76.2`, `92.2–103.2`, `106.0–118.2 s`).
  - **#4:**
    - a slap ramping into a slow grip hold (`10.21–11.61 s`);
    - a slow-motion sip (`18.72–21.72 s`);
    - a bite jolt into a slow hold (`28.19–29.66 s`).
  - **#10:** a pullback ramp into a near-hold (`1.23–1.93 s`); whip ramps.
  - **#21:**
    - a gimbal pull-back ramp, then a `~0.65 s` slow-motion hold at the squat's bottom (`48.40–49.03 s`), then a
      ramp up;
    - sped-up ascents (`49.93–51.23 s`).
- **Frequency:** 4 Shorts.
- **Motion:** as listed.
- **Anchoring:** the whole plate.
- **Build class:** (f).
- **TOB:** ramp a rep set fast, then drop to real time or slow motion for the last rep or the hold (needs 60 fps
  capture on the iPhone); keep 30 fps delivery. Pair with D3 or C5.
- **TOB formats:** TB, AI, TR, CA, LO, LG.

### J4. Freeze frame and still push-in

- **Where:**
  - **#11:** a `2.24 s` instructional freeze (see E9); a `0.70 s` punchline freeze under `ELITE` with the crown
    (`10.03–10.73 s`).
  - **#4:** a `1.17 s` freeze with the knee aura (`17.55–18.72 s`).
  - **#13:** freeze-frame cut-outs floating over a moving blurred plate.
  - **#14:** still-frame push-ins of `+4.0%` and `+4.7%` (`27.93–29.13`, `31.43–32.57 s`).
  - **#20:** a still-photo Ken Burns of `+11%` (`56.27–58.20 s`).
- **Frequency:** 5 Shorts.
- **Motion:** freezes of `0.7–2.24 s`.
- **Anchoring:** the whole plate.
- **Build class:** (f).
- **TOB:** a freeze with a shutter SFX plus an E9 line, or a punchline freeze under a hero title or LEGENDS badge.
- **TOB formats:** TB, MB, QZ, LB, AI.

### J5. Whip pan and masked invisible cut

- **Where:**
  - **#2:** an in-camera whip pan (`33.20–33.70 s`).
  - **#10:** whip pans (`22.30–22.83`, `38.90–39.30 s`) with sub-bass whooshes. A black pillar masks an invisible
    cut at `39.03–39.10 s`. Plus a whip-tilt at `24.53–25.07 s`.
- **Frequency:** 2 Shorts.
- **Motion:** about `0.4–0.5 s`.
- **Anchoring:** in camera.
- **Build class:** (f).
- **TOB:** gimbal whips between stations or rooms with a whoosh. Hide cuts behind pillars or rigs.
- **TOB formats:** CA, LG, LO, AI.

### J6. Graphic-driven transitions and overlay-bridged cuts

- **Where:**

  | Short | Use |
  |---|---|
  | #5 | Lightbulb to white flash (`0.27 s`). A gauge **held across** the `15.33 s` cut. |
  | #3 | Flying cash bridging the `20.70 s` cut. |
  | #12 | Stickers and the 3D neck held across punch cuts. |
  | #13 | A chart sliding down **as** the transition (`49.70–50.35 s`). |
  | #11 | Blurred background plus a PiP scaling in (`31.33 s`). |
  | #17 | 13 timeline slides, 8 centre scale-ins, 4 slide-overs, 4 blur-to-sharp reveals. |
  | #6 | Mystery-card fade plus a calendar slide covering a jump-out cut (`1.13–1.30 s`). |
  | #18 | The card scale and dissolve that rea-video mistook for wipes. |
- **Frequency:** 8 Shorts.
- **Motion:** `0.13–1.0 s`.
- **Anchoring:** screen-fixed.
- **Build class:** (a) + (f).
- **TOB:** a card or canvas slide as the cut with TOB ease. Persistent HUDs and banners stay across cuts. The
  flash goes to chalk, never pure white for long.
- **TOB formats:** SF, TB, LB, MB, CA.

### J7. Match cut / jump-out cut

- **Where:**
  - **#21:** centre-framed squat match cuts, barbell → Smith → hack (`50.47`, `51.23 s`).
  - **#6:** jump-out cuts `1.58× → 1.00×` (`1.20 s`) and `1.515× → 1.00×` (`44.63 s`), covered by graphics.
  - **#11:** a `−30%` jump-out into a freeze (`34.23 s`).
  - **#8 and #12:** 14–16 scale-change cuts.
- **Frequency:** 5 Shorts.
- **Motion:** hard cuts.
- **Anchoring:** the whole plate.
- **Build class:** (f).
- **TOB:** a match cut of the same move across WARRIORS → SPARTANS → LEGENDS variations, centre-framed, or
  member → coach.
- **TOB formats:** TB, LB, TR.

### J8. Seamless loop pull-out

- **Where:**
  - **#3:** a `−44%` pull-out back to the frame-0 clone, the clause unfinished.
  - **#9:** pose, caption band (`y ≈ 1003 px`) and full board match frame 0.
  - **#11:** a pixel-exact `−16.5%` pull-out (`scale 1.000`, `200/200` inliers); the spoken line loops.
- **Frequency:** 3 Shorts.
- **Motion:** `2–4.5 s` pull-outs.
- **Anchoring:** the whole plate.
- **Build class:** (f).
- **TOB:** end on the reverse of the opening push-in with an unfinished sentence that runs back into the hook.
- **TOB formats:** TB, LB, MB, SF.

### J9. Impact camera shake on pop-in

- **Where:** #4. A `~0.53 s` damped shake on the footage layer only, under a rock-steady gauge and captions
  (`39.28`, `40.67`, `42.78 s`).
- **Frequency:** 1 Short.
- **Motion:** `0.53 s` damped.
- **Anchoring:** the plate.
- **Build class:** (f).
- **TOB:** very subtle, critically damped (ζ ≥ 0.86 per README), or skip. TOB motion is "decisive, never bouncy".
- **TOB formats:** CA, LG.

### J10. Practical light cue (in camera)

- **Where:** #10. The Dark Side ceiling LEDs switch from black to full at `29.60 s` on "Let's go!"
- **Frequency:** 1 Short.
- **Motion:** about 0.13 s.
- **Anchoring:** in camera.
- **Build class:** (f) (shot, not built).
- **TOB:** a lights-on reveal of a studio or the Ladies Only room for a launch.
- **TOB formats:** CA, LO.

---

## Note: captions are not catalogued as motion graphics

All 21 Shorts burn in single-line, phrase-by-phrase captions with no karaoke and no box. They are placed per
shot into empty space:

- **Bands:** 3–9 bands per Short (#4, #5, #11, #21).
- **On a split seam:** #2, #5, #13, #20.
- **Speaker-positioned:** answers over the speaker's chest (#8, #12).
- **Hidden while a graphic talks:** #10, #14 flat-lays, #1 reveal.

Inverted black-fill captions appear in #10 and #14. TOB keeps the placement logic and uses Cairo 900 with Bebas
and one red keyword block (spec §3).

---

## Summary table: build class → element types → priority for TOB

Priority comes from how many of the 10 TOB formats use the element (from each entry's **TOB formats** line):

- **high:** 5 or more formats;
- **medium:** 3–4;
- **low:** 2 or fewer.

Elements are listed under their **primary** class; secondary classes are in brackets.

| Build class | Element (ID, TOB formats) | Priority |
|---|---|---|
| **(a) 2D HTML/CSS/SVG card** | B1 Section / chapter banner (10) | high |
| | B4 Callout label + arrow (7) | high |
| | B5 Name / credential card (7) | high |
| | C5 Rolling odometer counter (7) | high |
| | F2 Animated vector arrows (7) [b] | high |
| | B2 Exercise / move title (6) | high |
| | C3 Info card / pill (frosted → square onyx) (6) | high |
| | E3 Anatomy diagram card / separate figure (6) [c] | high |
| | H2 Framed clue PiP (6) | high |
| | H3 Blur-to-sharp reveal (6) | high |
| | C2 Animated chart card (5) [b] | high |
| | C6 Comparison / summary grid (5) | high |
| | C7 Before / after card (5) [f] | high |
| | D2 Gauge / meter HUD (5) | high |
| | D3 Timer / stopwatch / clock (5) [b] | high |
| | H5 Photo grid / video wall (5) [b] | high |
| | H6 Graphic canvas background (5) | high |
| | H8 Flat-lay cut-outs and prop stickers (5) [b] | high |
| | A3 Roadmap grid / card bank (4) [b] | medium |
| | A6 Weekly schedule calendar (4) | medium |
| | A7 Timeline ruler / rail (4) | medium |
| | D1 Scoreboard HUD (4) | medium |
| | D4 Instant-replay viewfinder (4) [f] | medium |
| | H1 Circular PiP bubble → square PiP (4) [f] | medium |
| | C8 Product / offer promo stack (3) [c] | medium |
| **(b) 2D with person matte (depth sandwich)** | B3 Behind-subject hero title (7) | high |
| | A1 Tier list board → level ladder (6) [a, d] | high |
| | E7 Person cut-out sticker / puppet (6) | high |
| | E6 Silhouette outline glow (5) | high |
| | E8 Presenter keyed over canvas (5) | high |
| | A2 Tier placement drop (4) [a] | medium |
| | B7 Verdict stamp X / ? / stamp (4) [d, e] | medium |
| | E5 Full-body tint flash (4) | medium |
| | B6 Social-proof cards behind head (3) | medium |
| **(c) 3D object render** | A5 3D rank medal / crown → level badge (5) [e] | high |
| | C4 Frosted 3D price / counter card (5) [b] | high |
| | I3 3D anatomy / model card (4) | medium |
| | H9 2.5D / 3D map (3) [a] | medium |
| | I1 3D lightbulb → flash (3) [b] | medium |
| | I2 3D hologram projection (3) [d, b] | medium |
| | I4 Particles / cartoon FX (0, banned) | low |
| **(d) Planar / 3D-tracked to footage** | F1 Tracked ROM laser / arc / angle (5) [e, b] | high |
| | G5 Object glow / outline (5) [b] | high |
| | C1 Evidence / study card (4) [a, b] | medium (must-have for SF / MB) |
| | G1 Tracked architectural / surface callout (4) [b] | medium |
| | F3 Floor-plane spotlight / runway (3) [b] | medium |
| | G2 World-tracked item tags (3) | medium |
| | G3 Doorway neon line trace (3) | medium |
| | G4 3D contour wireframe on hardware (3) | medium |
| **(e) Body-tracked (pose / mesh)** | E2 Muscle glow (5) | high (not for female coaches / LO) |
| | E1 Skin-blended anatomy overlay (4) [b] | medium (not for female coaches / LO) |
| | E4 X-ray reveal (3) [d, b] | medium |
| **(f) Footage manipulation** | J1 Digital punch-in / push / pull (10) | high |
| | H4 Split-screen stack / clone (7) [a] | high |
| | J3 Speed ramp / slow-motion hold (6) | high |
| | E9 Freeze-frame alignment laser (5) [a] | high |
| | J2 Digital pan / reframe (5) | high |
| | J4 Freeze frame / still push-in (5) | high |
| | J6 Graphic-driven / overlay-bridged transitions (5) [a] | high |
| | A4 Split-screen ladder (6) [a] | high |
| | G6 Prop multiplication / stop-motion build (4) [b] | medium |
| | H7 Blurred letterbox / blurred backing (4) | medium |
| | J5 Whip pan / masked cut (4) | medium |
| | J8 Seamless loop pull-out (4) | medium |
| | J7 Match cut / jump-out (3) | medium |
| | J9 Impact camera shake (2) | low |
| | J10 Practical light cue (2) | low |

### Reading the table

- **Build first:** class (a) cards and class (f) camera moves cover most high-priority elements (banners,
  callouts, counters, HUDs, PiPs, splits, punch-ins) with HTML/CSS plus ffmpeg or the renderer.
- **The matte is the gate for class (b):**
  - one per-frame person matte unlocks seven types: B3, A1, E7, E6, E8, E5 and B7;
  - Jeff uses it in 17 of 21 Shorts;
  - it is the biggest single capability to get right.
- **Body tracking (e) has two limits:**
  - **Excluded reels:** it serves technique, myth and science reels, but never female-coach or Ladies Only reels.
    Those need the anatomy figure (E3, high priority).
  - **Reach:** its only high-priority element is E2 muscle glow. True mesh-warped anatomy (E1) is medium priority
    and the hardest build (#3 card).
- **3D (c):** only the level badge (A5) and the extruded counter card (C4) reach high priority. The rest is
  occasional garnish.
- **TOB-specific must-haves beyond raw format count:**
  - **A4 split-screen ladder and A1 level ladder:** these are how TOB shows WARRIORS → SPARTANS → LEGENDS;
  - **C1 evidence card:** the spec forbids unsourced science on screen;
  - **E3 anatomy figure:** mandatory in Ladies Only reels.
