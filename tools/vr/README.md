# G4 Social Studies VR kit (`tools/vr/`): one weekly VR page, with Lesson B of the week

Ported 24 Nov 2026 from the G3 SS kit (optima-3rd-social-studies/tools/vr, "Build the Diorama"). Same engine and 17 game types, restyled for the Florida Files.

Theme: **Field Files** (VR). The teacher is stuck inside Canvas, so Opti (the Florida History Team's owl, on the student's side of the screen) sends the student out to the real place. The student sends back ONE thing, and it lands in her file. Badge = Field Seal W.
No headset: **Desk Day** (Opti's desk): one game + 2 sentence frames (20+ words) → **Download my answers (PDF)** with the red **Desk Day · FILED** stamp → upload to the same Canvas assignment.
Pattern A = build with 4-6 model kinds (10 pieces or fewer), ONE photo. Pattern B = scout a map, ONE video (30 s or less, 2 spoken sentences). Weeks alternate strictly (17 B, 18 A, ...).

**Text only.** oao-audio-budget: G4 VR pages have no audio. week.json has no `voice`; check_vr fails if a voice line or audio file appears.

```
python3 check_vr.py weeks/WW/week.json                        # rules (0 FAIL)
python3 build_vr.py weeks/WW/week.json out/G4-SS-Week-WW-VR-mockup.html
python3 check_vr.py weeks/WW/week.json out/G4-SS-Week-WW-VR-mockup.html   # + reading load per path
node playtest_vr.js out/G4-SS-Week-WW-VR-mockup.html 1150 out/pt
node playtest_vr.js out/G4-SS-Week-WW-VR-mockup.html 420 out/pt
python3 tools/vr/file_week.py WW        # from the repo root: vr-WW.html (repo mode) + assets/sparkle/vr-WW/img + engine copy
```
- `engine/` (ff-base.css, vr.css, vr.js, optima-logo.png): no week words. Repo copies go to `assets/sparkle/vr/`.
  Changes from G3: Florida Files colors (navy, gold, manila), grade/label/storage key come from `window.VR` (`gradeLine`, `alt`, `doneKey` = `oao.g4ss.vr.<W>`), timeline cards may use an emoji `icon`.
- `weeks/WW/`: week.json, credits.json, img/<key>.jpg. Repo copies go to `assets/sparkle/vr-WW/img/`.
- `add_img.py WW key images/<file> "<credit line>"`: the ONLY way to add a picture. It takes an image already in the repo, resizes it (≤1280 px, q62) and stores the credit line copied from that image's lesson (`{"line", "from"}`). No downloads. Never the unlicensed AI placeholders from Units 1-3; the credited `source-4-07..13-*-original.jpg` sources are fine. No credited photo? Use an emoji `icon`.
- Opti = `images/opti-owl.png`; help drawer = `images/vr-canvas-help-*.jpg` (both copied from optima-3rd-social-studies/images).
- `vr-assets.csv` + `vr-context.md`: copied from the G3 kit. Map and model names are checked against the CSV exactly. No costume/caricature/person models (check_vr bans them); objects stand for people instead.
- Hard limits (vr-context.md): no writing, labels or pictures in VR; every word lives in Canvas. check_vr fails a VR step that asks for writing.
- Desk Day games (engine/vr.js `GAMES`, all DATA in `studio.game`; check_vr validates each type and fails if a type repeats across weeks):
  17 timeline, 18 sort, 19 odd, 20 fill, 21 checks, 22 match, 23 clue, 24 order, 25 calendar, 26 memory, 27 dilemma, 28 panel, 29 wheel, 30 route, 31 reveal (branch only). Not used yet: trade, regionmap (regionmap is built for U.S. regions).
- Reading load: measured the G3 way (Opti's bubbles left out, printed separately) so it compares with G3 (G3 weeks 464-507). Warn above 450, FAIL above 520.
- Commit with explicit paths (`git commit -- <paths>`): another session may have files staged in this repo. Never `git add tools/vr` wholesale.
- Built 24 Nov 2026 in one sweep: project doc claude/g4-ss-vr-sweep.md. Week 31 (light page) first lived on branch `vr-31-light`; it is on main too, and is now v2 like the rest.

## v2 (weeks 17 to 31) · built 3 Dec 2026 · "Builds are models" + real Desk Day work
Ported from the G3 SS v2 kit (optima-3rd-social-studies commit 8dd43e4) with Grade 4 numbers. Every week has `"kit": 2`. There is no pilot left on v1;
build_vr.py / check_vr.py / vr.js stay in the kit (read-only) for any future week without `"kit": 2`.

```
python3 build_vr2.py weeks/WW/week.json out/G4-SS-Week-WW-VR.html        # preview, everything inline
python3 check_vr2.py weeks/WW/week.json out/G4-SS-Week-WW-VR.html        # must print 0 FAIL
python3 build_vr2.py weeks/WW/week.json ../../vr-WW.html --repo            # live page (file_week.py does this per week)
python3 -m http.server 8765 --bind 127.0.0.1                               # from the repo root; the playtest needs http (clipboard)
node playtest_vr2.js http://127.0.0.1:8765/vr-WW.html 1150 out/pt          # also 420 and 375 (needs playwright)
```
- `engine/vr2.js`, `engine/vr2.css` → `assets/sparkle/vr/` (load after ff-base.css and vr.css).
- **Builds are models, not labels** (Porter, 3 Dec 2026). Every Field File is a build that shows that day's lesson: 3 to 8 kinds of models,
  24 pieces at most (warn above 20), text pieces 3 at most. Text pieces in this CSV: number and letter models, every math sign (Dollar Sign too),
  Percent/Radical/Prime/Pi symbols, "(Math Symbol)", "Label - ...", every Whiteboard, and the virtue books used for their word. Not text: Relief Globe,
  California Map, Map Piece landmarks, Folded Newspaper, monuments, dollar bills, the textbook. Every model has a `why`. Pattern A = build, ONE photo.
  Pattern B = build in the map, ONE video (30 s or less) explaining it with 2 sentences. The "Done when" line names the model count.
- **Desk Day v2** (no headset, about 15 minutes): the week's game, then the **Field Check** (3 questions, 4 choices, real Grade 4 mistakes, a miss comes
  back in one Recheck round), then notes 8 words · 2 sentences 7 + 7 (capital + end mark) · evidence 10 · reflection 15. **Copy my page** stays locked
  until all 6 parts are done; students paste it into Canvas (Start Assignment → Text Entry → Submit Assignment). No PDF.
- Every Field Check question has `src`, a line copied from the Lesson A or B page; the checker fails if it is not on the page.
- check_vr2.py also fails: reuse of a unit quiz item (`ss-4-assessment-uUU.html`, questions AND choices) or a lesson Quick Self-Check question,
  choice or feedback line (3+ shared content words covering 60% of that item and half of the page string, so topic words alone don't count);
  give-away cards (same word, date or month on both sides); fewer than 4 choices; the same game or build as last week; reading load 650+ words per path;
  an average sentence over 14 words, any over 20, a paragraph over 3 sentences; British spelling; idioms; lines cut off at "Dr." or "U.S.";
  any voice line or audio (G4 stays text only).
- Labels ("👀 What am I looking at?", "Done when:", step headers) are not counted as sentences.
