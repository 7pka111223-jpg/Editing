# TOB reel formats

The 10 formats, each a `templates/<format>.json` skeleton: `beats` (used by `storyboard.py` only), `layers`, `muscles`, `sfx`, `cta` and an `intake` list of questions. Copy the template to `projects/<name>/reel.json`, ask every `intake` question, fill the answers, run `scripts/validate.py`, then `storyboard.py shotlist` (before filming) or `storyboard.py board` (before rendering).

Language: Egyptian Arabic, sometimes mixed with English. Levels are always `WARRIORS`, `SPARTANS`, `LEGENDS`. CTA is always "DM `<keyword>` on Instagram" with `@tripleonebars`; the keyword is set per reel (ask, never guess).

## Placeholders and intake
Every value the user must supply is a `{{PLACEHOLDER}}` (for example `{{KEYWORD}}`, `{{COACH_NAME}}`, `{{CTA_HEADLINE}}`); templates carry no invented copy or offers. Each placeholder is listed in the `fills` field of an `intake` question. Ask the question, replace the placeholder, and delete the `intake` list. `validate.py` fails on any remaining placeholder (naming its JSON path) and on a leftover `intake` list.

## Rules every format follows
- **Hook at frame 0.** No intro, logo or greeting. The caption is already on screen and the coach is already talking or moving. A hook beat has `hook: true` at `t: 0` with a `caption` and a `hook_pattern` (visual + text + sound). Impact SFX on frame 0.
- **First cut late** (Jeff's median is 2.7 s). Graphics provide the change, not fast cutting (median 18 cuts a minute).
- **About 10 SFX per reel**, each on a graphic event: pop (card in), tick (counter), ding (level or right answer), buzz (wrong), whoosh (whip), riser (before a reveal), impact (hook), click (UI), shutter (freeze).
- **Proof on screen** for every claim; **muscles lit up** as they are named; **captions are a system layer** (`work/captions.json`) and hide while a `holds_screen` component shows.
- **Muscles:** on-body only for Bebo and Sameh, upright moves, and never in `ladies-only-promo`. Farah, Rowaida and Donia use the anatomy figure. An on-body beat whose guard fails falls back to the figure and `work/fallbacks.json` records why; the board prints it.
- **Cut-out beats** need a locked phone and 3 s of empty background (clean plate).
- Colours and fonts: TOB tokens only. At most one Triple Red keyword block per caption.

## 1. technique-breakdown (30 s)
Hook: coach mid-rep, title STOP THIS behind the coach (depth sandwich). Beats: hook, name card, THE FIX banner, cue callout line plus on-body muscle (chest) with gimbal-follow, rep HUD, recap, CTA. Intake: footage, transcript, coach, music, movement + mistake + fix, muscles (target and assisting; on-body or figure), keyword.

## 2. myth-busting (30 s)
Hook: myth banner plus a red X callout and a buzz. Beats: hook, the truth, evidence card (`holds_screen`), muscle figure, takeaway, CTA. Intake adds each claim and its source. The skill finds author, year and journal in a primary source (PubMed or the journal) and the coach confirms them on the board.

## 3. quiz (28 s)
Hook: question card with athletes already in frame. Beats: hook, wrong answer (red tint on that athlete, buzz), second question, right answer (chalk outline plus a check, ding), CTA. Needs a locked phone and a roto (`roto.py` when several people are in frame). Intake adds the questions, which answer is right and who is who.

## 4. transformation (30 s)
Hook: before/after split flash (`counter` split). Beats: hook, athlete name card, months counter, level ladder highlight, CTA. Intake adds the athlete, the before and after footage (and times), how long it took and which TOB level.

## 5. class-announcement (24 s)
Hook: NEW CLASS title behind the coach. Beats: hook, coach name card, day/time/branch banner, who it is for, CTA card. Intake adds class, day, time, branch (CFC or New Cairo), price if shown, keyword.

## 6. athlete-interview (40 s)
Hook: the athlete's strongest line with a name card at 0.3 s. Beats: hook, question 1, show it (picture-in-picture b-roll, gimbal-follow), key moment (ring callout), advice, CTA. Name card and spatial captions beside the speaker. Second angle on the Osmo Nano when available (clap to sync).

## 7. science-fact (32 s)
Hook: STUDY SAYS banner with the finding. Beats: hook, evidence card (author, year, journal; `holds_screen`), muscle figure, apply it, CTA. Intake asks for each claim and its source; the skill (not the user) finds author, year and journal in a primary source for the coach to confirm. Nothing unsourced renders.

## 8. level-breakdown (30 s)
Hook: blurred level ladder with a "?" (`teaser: true`). Beats: hook, then the ladder highlighting WARRIORS, SPARTANS and LEGENDS in turn, where to start, CTA. Intake: what an athlete can do at each level.

## 9. ladies-only-promo (24 s)
Hook: LADIES ONLY title behind the coach. Female coaches, `mode: "figure"` muscles only. Beats: hook, coach name card, anatomy figure, when and where, CTA with keyword LADIES (the last one used).

## 10. lead-gen (24 s)
Hook: the pain point as a title (STUCK?). Beats: hook, ring callout on the cause, what they get banner, how, CTA. Intake: what the DM gets them, the pain line, keyword.

## Shot list and board
`storyboard.py shotlist <format>` writes `projects/<name>/shotlist.md`: phone locked or gimbal-follow per beat, coach on the left or right third, a 3 s clean plate for each cut-out beat, the lines to say, whether an Osmo Nano angle is needed (clap to sync), iPhone settings (4K 30 fps, HDR off, AE/AF lock).
`storyboard.py board <reel.json>` writes `TOB_MEDIA/<name>/storyboard/index.html` (one still per beat with time, caption, components, muscle, SFX, claim source) and copies `board.md` to `projects/<name>/`.
