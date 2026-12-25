---
name: babi-vlog-reels
description: Ariel ("Babi") playbook for simple vlogs and caption reels that are NOT storytelling recaps. Covers run vlogs (Babiontherun, run-every-day series), friend and day vlogs, surprise moments, and vlog-style reels with small on-screen captions. Covers moving AirDropped clips to the right folder on "Babi's 2TB", picking good clips, a selects timeline in Final Cut, tight vlog cuts in the Edits app or Final Cut, one-word captions, and exporting. Use for "make a vlog", "edit this run", "put the good clips in a timeline", "add captions". For a reference reel to copy, also use babi-copy-format. For to-camera promo reels, use babi-simple-reels. For talking-head storytelling recaps with B-roll bursts, chat pops and music (Stu / office reels), use babi-storytelling instead.
---

# Babi vlog and caption reels

**Shared settings and tools: read `~/.claude/babi-skills/shared/SETTINGS.md` first.** It covers Rec. 709 projects, the Instagram safe zone, caption geometry, working on Babi's own edit in place with Replace, Final Cut import gotchas, and the helper scripts. It applies to every Babi skill.

These are quick personal vlogs and caption reels. Every rule here came from the user correcting Claude's cuts. It's a living document: after each correction, add the lesson with numbers, then commit and push (see the end of this file).

## Where things live (drive "Babi's 2TB")
- **Raw footage:** `/Volumes/Babi's 2TB/Babiontherun/Fall26/Media/Vlogs/<Mon D Title>/`. Examples: "Nov 11 Night Rain Run", "Nov 13 Evan Genia Run".
  - "Put the airdropped vids in the corresponding folder" means: take the newest `IMG_*.MOV` in `~/Downloads` (check the creation dates), make a new dated folder like the existing ones, then copy, `cmp`, and delete the Downloads copy.
  - Ask if the date or title is unclear.
- **Finished exports:** `/Volumes/Babi's 2TB/Babiontherun/Fall26/Exports/<Category>/<Mon D Title>/`, where the category is Runs, Vlogs, Ads, Yaps, Tawonga Work, Trial Reels or START2FINISH. Every project gets its own folder, even with one file, and all versions go inside it. Name files "<Mon D Title> V#.mp4". (The old `Exports/PERSONAL/` folder was split into these categories on Nov 25 2026; there are no loose files at category level.) The drive rules are in `/Volumes/Babi's 2TB/ORGANIZER.md`.
- **Final Cut library:** `Fall26/Fall26 FCP12.3.fcpbundle` on this Mac (wide-HDR). Put XMLs in `<run folder>/XML/`.
  - **Check versions first.** This MacBook Air runs macOS 26 with Final Cut **12.3** (build 450152). Final Cut 12.4 needs macOS 27, so the App Store offers no update here.
  - `Fall26 20261018_1446_EDT.fcpbundle` was saved by **12.4** (its `CurrentVersion.plist` catalogVersion says `12.4`), so 12.3 refuses to open it. The Nov 13 Evan Genia user trims (10:32–10:38) are stuck in it.
  - Before promising to "open" a library, compare `catalogVersion` with the installed app's `CFBundleShortVersionString`. If the library is newer, either export XML from a Mac with 12.4 or rebuild from the run's XML into the 12.3 library.
  - To import XML into a new library: `open -a "Final Cut Pro Creator Studio" file.fcpxml`, then choose New… in the "which library" dialog.
- **Edits app** (Instagram Edits for Mac): exports go to `~/Movies/Edits/Exports/`. Copy the final export to its project folder under Exports/<Category>/, or to Downloads if it isn't a run vlog.
- Office or Stu work lives on `/Volumes/4TBSSD_4/Babi NR Content/`. That's the storytelling skill, not this one.

## Workflow
1. **Ingest** (as above), then probe with ffprobe. iPhone footage is HEVC 10-bit HLG, vertical (rotation −90), at mixed fps (24/30/60/120). Some clips have a second `apple_apac` spatial-audio stream, so always use `-map 0:a:0`.
2. **Transcribe** every clip with word timings: faster-whisper small.en, and medium.en for unclear lines. Read the whole transcript.
3. **Look** at contact sheets (`ffmpeg -vf fps=…,scale=-2:180,tile=…`) to see what each clip shows.
4. **Pick and cut** using the rules below.
5. **Build** in the tool the user asked for:
   - **Final Cut** ("put them in a timeline"): FCPXML with an event "<Mon D Title>", a project with the selects, and a `<note>` per clip. Import with File › Import › XML.
   - **Edits** ("open Edits"): pre-cut segments with ffmpeg, then import and assemble (see the Edits recipe).
6. **Verify** the export with ffprobe (duration, scene cuts, audio cross-correlation against the planned cut) and a frame sheet. Report what you checked and what you couldn't (you can't hear the mix).

## Cut rules for vlogs (from the user's re-edit of "Nov 11 Night Rain Run": 51.6 s → 35.3 s)
- **Cut B-roll with no talking.** They deleted a jacket-on shot.
- **Keep only 1–2 of any repeated reaction.** They cut 4 "Ah!" clips down to 1.
- **Trim each reaction to the sound itself:** just "Bruh" (0.55 s), just "argh argh argh" (1.3 s), a 0.8 s "Ah".
- **Split out pauses over about 1 s inside a sentence.** They removed 1.3 s from the middle of "feeling spectacular now … crazy how that shakers changed".
- **End right after the last spoken word.** Drop the trailing peace sign or gesture.
- **Ignore off-topic takes.** In the rain run that was the Golden Run Group "all paces welcome" promo takes.
- **Keep the main spoken lines in order:** intro (day count), the "I'm tired / it's raining" setup, the reactions on the run, then the outro ("of course I feel better… good night").
- **Repeated line = use the LAST take** (Babi, 2026-11-16, Day 17 run): "if I say the same line multiple times, the last one is usually the good one, because that's when I was satisfied and stopped re-recording." This holds across clips too, not just inside one:
  - Day line said in IMG_0572 and again in IMG_0576 → 0576. "I got it done" (0584) vs "we got it done" (0585) → 0585. Two outros ("have a good night" in 0585 and 0586) → keep only 0586's.
  - Inside a clip: "but honestly it's kind of nice to… but honestly it's kind of nice" → second one; "keep your… keep your perspective intact" → start at the second "keep".
  - Whisper can merge a restart into one line with wrong word times (it put "Keep your perspective" at 2.1 s when the kept take starts at 4.33 s). Re-transcribe the rendered cut; a doubled phrase there means a retake slipped in. Find the real onset with 50 ms RMS.
- **A stranger / street moment** ("I came up to some random dude"): keep the whole ask and the answer in one piece (13.7 s on Day 17, including the ~1.3 s wait before the "No"), then his reaction lines after it.
- **Never "fix" what he says.** He said "day 12" when the user called it day 11; it was kept as spoken.
- **Selects timeline** ("choose the good clips and put them all in a timeline"):
  - Use the last clean take of each retake.
  - Trim false starts and dead air, plus lines like "Alright, I'm filming already".
  - Keep shooting order, or story order when it reads better (e.g. "just got to Duncan's house" before "what are you guys doing").
  - Don't add music, captions or B-roll yet.
- **Surprise or friend moments** ("10K Cake Surprise", 35.6 s): setup line → confusion → the locked door → the reveal through "thanks guys" → one reaction line → candles → "I love you guys". Cut the long cheering stretches and the pause before the candles.

## Babi's finish of "Nov 16 Day 17 Run" (87.5 s, 24 pieces → 85.4 s, 21 pieces; "overall really good")
Read from his export `~/Desktop/FCP Babi/Nov 16 Day 17 Run.m4v` by matching its audio back to the source clips (no screen needed). He kept the take choices, the order, the whole stranger moment and the captions untouched. What he fixed:
- **"You cut some words off."** Whisper word times are not cut points. Every edge must be checked on 50 ms RMS of the source before building:
  - **Clip-start words get stamped at 0.0 s.** IMG_0580 "You see" was stamped 0.00 but speech starts at 1.05 s → I left 0.92 s of dead air. IMG_0571 "Also" stamped 0.00, real onset 0.55 s → 0.43 s of dead air. He trimmed both. Start = RMS onset − ~0.1 s, never the whisper time.
  - **Word ends run past whisper's end.** "perspective" (IMG_0576) kept sounding to 25.55 s; my out at 25.46 clipped it; he pulled it to 25.64 (+0.18 s). Out = where RMS falls to the noise floor + ~0.1 s; the old "+0.14 s after whisper's end" pad is not enough for long last words.
  - **A lead-in word sits before whisper's start.** "Yeah, it's kind of hard…" — "Yeah" starts at 6.15 s, whisper put the line at 6.32, so I cut into it; he opened it to 6.15. In a vlog keep a natural "Yeah," lead-in (unlike storytelling reels, where lead-ins are dropped).
  - The stranger clip's tail: he let it run 0.49 s longer (to 18.44 s) to keep the last sound after "have a good night".
- **He deleted "But yeah, absolutely brutal"** (IMG_0572, 1.3 s): a leftover fragment of a line whose main part I had already replaced with the later take. When the last take replaces a line, drop the whole earlier clip, not just the repeated sentence.
- **He deleted "I love you"** (0.56 s) and kept "Have a good night" in the outro.
- **Too many short pieces at the end.** I had split "give me tips / been running a 5k / structure it better" into three blades with nothing removed between them (20.53–23.77, 23.77–27.73, 27.74–29.01); he joined them into one 8.5 s clip. Never leave a through-edit: if a planned pause cut removes < ~0.2 s, merge the pieces. He kept the 0.9 s "but I think… I should" pause.
- **Ending:** he let the last clip run to its end, 0.5 s after "tomorrow" (15.49 s), instead of my cut at 14.97. Leave ~0.5 s after the final word; "end right after the last word" still means no trailing gesture.
- **Captions kept as built** (Helvetica Neue Bold 40, one word, y ≈ 1235): this is the approved vlog caption look in Final Cut.
- **Reading his edit:** slide 0.5 s windows of the export's audio over every source clip (normalised cross-correlation, ignore near-silent source windows or the silence matches everything), merge runs with a constant offset, then walk each edge in 10 ms steps.

## Beat-matched trial-reel variants from his edit (Nov 22 Tony, 2026-11-24)
Babi's "Nov 22 Tony Pulled through fun edit V1" (52.3 s, Burna Boy "Bigger") did well; he asked for 6 variants + 3 on a new song, all captioned, cut to the beat like V1. Builder: `scripts/build_tony_variants.py` (data in `Fall26/XML/Nov 22 Tony/_work/`), output `Nov 22 Tony Pulled through fun edit V2-V10.fcpxml` (9 projects in one file, event uid kept, library uids reused).
- **Read his V1 first:** intro talk -> Tony's dad clip -> DROP on "and he pulled through" (Bigger's drop is at song 19.61 s, a -28 -> -8 dB jump; his clip lands on it exactly) -> ~14 s muted B-roll montage -> Hellen talking (+2/+3 dB) -> cafe B-roll -> final Hellen clip with NO music (+12 dB ramp at its start).
- **His music moves:** -13 dB under pre-drop talk, -9 -> 0 dB into the drop, 0 dB on the montage, -5 dB dip on montage clips with speech, -16 dB under Hellen (ramp starts 1 s before), back to 0 for B-roll.
- **His cuts sit on beats AND half-beats, +-0.1 s.** librosa's raw beats (+ midpoints) matched them; a constant-tempo fit didn't (Afrobeats syncopation). Snap each cut to the beat nearest his *ideal* timing (a running clock of his durations), not from the previous snapped cut: that drifted 0.5 s. Ideal-clock snapping reproduced his V1 within +-0.13 s (mean 0.05).
- **Minimum shot 0.26 s** (his shortest is 0.27). A shot with a spoken word gets a minimum length so snapping can't clip it ("magical morning", "carry the boats", "good morning").
- **New song: match loudness, not dB values.** Dog Days Are Over post-drop is -6.9 LUFS vs Bigger -13.8, so every keyframe got -7 dB. Its drop (124.715 s, "happiness hit her") takes the "pulled through" clip; grid 150.2 BPM.
- **Caption word rule:** a word counts if its centre is in the shot or >=40% of it overlaps, with whisper stamps > 0.35 s treated as their last 0.3 s. Verified by rendering each version's dialogue and running medium.en: captions then matched what's audible. Spell her name **Hellen** (Babi's spelling).
- **Babi's review (2026-11-24): "they're in", one fix he made by hand:**
  - **He deleted a tiny clip** in several versions: a 0.1 s IMG_1060 piece I copied from his V1, where it sat inside a compound clip trimmed to 0.1 s. When flattening his compound clips, keep only what's visibly on screen and drop any leftover under ~0.25 s. The builder now stops with an error on any clip shorter than 0.26 s.

## Unscripted talk-to-camera vlog with B-roll (Nov 30 "No More Run", Babi's notes on V2)
- **Unscripted = B-roll at random, not on the words.** Scripted/storytelling reels get B-roll that matches what's said; for an unscripted vlog Babi wants it to look like he dropped B-roll in himself in Edits: ~1 s shots in loose bursts (3 shots, face, 2 shots, face...), placed off the word timings. Word-matched B-roll ("long runs" -> a long-run shot) read as too polished.
- **B-roll = him running alone**, day or night (selfie run clips, wide shots of him on the track); a couple of run-club shots are OK. Never gym clips or the promo-with-a-mic clip.
- **Proof screenshots at the start** (Strava list): flip through all of them in date order, **stacked on top of each other to the side** (small cards ~440 px, cascading), and **gone by ~4 s**. Big cards over his face for 7 s were "covering my face for way too long". Then ~2 s of face before the first B-roll.
- **Captions: the yellow-highlight karaoke style** (white, active word yellow) for this kind of vlog, not one-word caps. Check every caption against the audio; whisper misheard "fast runs, slow" as "faster on slow".
- "Keep it as is" means the full clip, every frame: Field Producer's `uncut: true` keeps each line's exact in/out (the builder otherwise trims silence at every split point).

## Walk-and-talk vlog leading up to a meetup (Dec 2 Chad intro, Babi's phone notes on V2)
- **No B-roll laid over the talking clips** ("no clips over other clips"). The walking/arrival footage plays as its own clips in order instead.
- **Keep the in-between moments as real clips**: the wrong-elevator bits (a quiet "whew, that was a hot one", a service elevator with a cart, "now we're going to the right elevator") are the story, not retakes to drop.
- **Last-take rule has an exception:** the intro said three times (street IMG_2319, street 2322, elevator 2324) -> Babi chose the EARLIER street take. Prefer the take whose location fits the story order (street before the building), not just the last one.
- Quiet off-mic lines get no whisper words on the cut: set `caption_text: true` and the line's reviewed `text` so they still get captions.

## New versions of his best road-trip vlogs, from the raw footage (Dec 15 2026)
Babi's brief: "choose the five best performing ones… two versions… maybe the same start that you know worked, but a whole different vlog", plus brand-new vlogs from footage that was never posted. Builders: `S26/XML/Dec 15 Road Trip Reels/_tools/` (`lib.py`, `make_day1.py`, `make_day4.py`, `make_bowen.py`, `make_hostel.py`, `make_vanisland.py`, `make_horn.py`, `render.py`). Output: `Fall26/Exports/Trial Reels/Dec 15 Road Trip Reels/`. Footage map: `S26/Media/Vlogs/BC/ROAD-TRIP-CATALOG.md`.
- **Why it works:** the Day 1 road trip (Aug 23, 463k views) was re-posted unchanged as a trial on Dec 15 ("best decision i made all year") and blew up again. Day 4 re-uploads of his own phone edit got 50k (Sep 18) and 37k (Oct 1). The Nov 21 re-edits built from raw with a new structure got ~1.8k each. So keep **his proven start**: his hook take, his header wording, his route-map card (cropped from his phone edit, `frames/map_card.png`).
- **Two versions per original:**
  - **V2 = same hook, same arc, tighter, with unused moments.** E.g. Day 1: road rage ("he just overtook me and now he's going slower than I was"), "it's pouring, we need some Wendy's", the other beach line. Day 4: the cat, "Duncan bitched out, Jaden is driving the next six hours", "beer is cheaper in Alberta".
  - **V3 = same start (his other take of the hook), a different vlog.** Day 1 = everything that went wrong (broken car, gas line, phone cracked, "we're late", "kind of a shitty site"). Day 4 = prairies turn into mountains + his "I'm not stopping posting" rant (IMG_1178). Hostel = the next morning running with two dorm strangers. Bowen = a 36 s fast version.
- **New vlogs hide in the days he only posted once.** Sep 4 (Vancouver Island) had the engine-bay breakfast sandwiches, a whale at the campsite and asking the ferry crew to blow the horn; Sep 9 had a second horn ask. Neither was ever posted.
- **His phone edits are in the AirDrops** (UUID / 32-hex names, no camera metadata, 60 fps). File them in `S26/Exports/Vlogs/BC Road Trip Phone Edits/` and match them to posts by transcript; they show his structure and the map card.
- **Don't use:** IMG_1107 (a slur at the end), IMG_1053 (politics).

### Tooling lessons from that night
- **whisper.cpp word times are off by 0.3–1 s** (large-v3-turbo, no DTW): a cut ended before "car" and a "Mama mia" from the wrong place slipped in. Use whisper.cpp (`whisper-server`, ~2× realtime on Metal) only to catalog; cut and caption from **faster-whisper small.en on the GPU** (`device="mps"`, `compute_type="float16"`, ~1× realtime), `fw.py`.
- faster-whisper sometimes drops lines (crew speech, "Duncan bitched out…"): `lib.find` falls back to the catalog transcript and prints `(fallback timing…)`. Fix every fallback before rendering (use the accurate model's wording, e.g. "eight to seven", "all right" vs "alright").
- **Stretched or soft first words get skipped** by `snapw` ("Alright, the time is" vanished; "It's" clipped). `lib.line` now never starts after the first word's RMS onset (noise floor +10 dB) − 0.1 s.
- A `pad_end` past the clip's end crashed `tighten`: clamp to the clip length.
- **ffconcat lists break on the apostrophe in "Babi's 2TB"**: keep render temp files on the Mac (`TMPDIR`), never on that drive.
- With Google Drive syncing, the CPU was pegged (load ~250): libx264/libx265 took a minute per piece. **Encode with `hevc_videotoolbox` main10** (HLG tags kept): ~4 s per piece.
- AirDrop filing: 1,005 of 1,426 files were already on the drive (same name + size, then `cmp`): delete those from Downloads, copy only the rest.

## Calm cinematic edits from old FX30 footage (San Francisco, Waterloo, Yosemite, Dec 24 2026)
Babi on San Francisco V1: "I definitely love it", but "the start is just pretty buns". Kept: the landmark (Golden Gate) lands exactly on the beat drop with the place name on it, and the last shot is Babi in front of that landmark.
- **Never open on a mumbled camera-test clip.** Open on one long moving shot (driving through the tunnel towards the bridge) with an inspirational line Babi said in any older video laid over it, then drop. Offer several lines, one version each (V2A to V2D).
- **Finding lines:** search the transcripts of posted reels. Take the voice from the export or yt-dlp, isolate it with demucs (`song-venv`), tighten pauses over 0.34 s, re-transcribe the cut.
- **Shape:** 5 to 12 s intro at low music, hard cut on the drop, then 4-beat shots (about 1.7 to 2.1 s), landmark shot 6 beats, final shot 7 to 10 beats. 43 to 58 s. One song.
- **The drop is the loudness jump, not the nearest beat:** measure 40 ms RMS. Cigarette Daydreams tracks a beat at 12.59 but hits at 12.79; I'm God (slowed) hits at 29.87; Show Me How (slowed) 28.33.
- **Colour:** untagged FX30 clips are full-range S-Log3: state `in_range=pc:in_color_matrix=bt709`, separate LUTs for day, dusk, snow and night (`mk.py`). Clips tagged bt709 only get a soft curve.
- **Look at 10 frames per clip first** (`strip.py`); the whole-clip thumbnails hide camera shake.
- Builder: `scripts/calm-cine/` (`eng.py` = clips, mp4s, one FCPXML with a project per version). 1.7 min per edit on this Mac; two clip encodes at once, more pushed the load past 100.
- Verdict on V2 and on the Waterloo and Yosemite edits: pending.

### Voice line stacks and the film look (Dec 25 2026; Babi's verdict on the builds pending)
- **Give Babi way more voice lines, not three or four.** "Put them all on top of each other… click on each one, press V, listen, next." One enabled pick, every other line on its own lane with `enabled="0"` (28 lines San Francisco, 23 Waterloo). End-align them all 1 s before the drop, so any pick lands right. The song is cut at the drop (`split()`), so trimming the opening can't move the hit.
- **Where the lines come from:** old reels, exports and voice memos on the drives. Isolate the voice (demucs), tighten pauses, then re-transcribe every cut line; about 10 of 45 had a clipped or stray word at an edge.
- **Film look** (`film.py`, `F *` LUTs): lifted blacks, held-back whites, warm highlights, teal shadows, plus soft glow around lights, a light vignette and grain 14. Check hoodie slogans and signs on the frame sheet.
- Specs: `stack.py` (stacks), `long.py` (2:23, own lines as narration, music ducked), `night.py` (45 s, no talking).

## Captions
- **Ask** each time unless the user already said. For example, the cake surprise was "no captions".
- **Vlog captions in Final Cut (Day 17 run, 2026-11-16):** the storytelling caption look (Basic Title, Helvetica Neue Bold, white, soft shadow, lowercase, no punctuation) but **one word per title**, "pretty small" = size 40, **every title the same size**, a little below the middle (Position `0 -165`, ≈ y 1235). Time them from the cut's own audio. Builder: `scripts/build_day17_example.py` (from-scratch FCPXML, mixed-fps iPhone clips, 30 fps Rec. 709 project). Babi kept them unchanged in his finish.
- **Vlog captions (Edits):** auto captions, **one word at a time, small (20pt), no commas, periods or question marks**.
- **Bold social captions** (Avenir Next Heavy, yellow key words) are the **babi-simple-reels** style; use them only if asked.
- **"Captions like this reference reel":** see babi-copy-format.

## Edits app recipe (computer use)
- **New project:** File › New project (via app_menu). Double-click the title to rename it. Media › Import (cmd+shift+G with a path works in the picker; type-select the folder name, then Return). Each project has its own media library.
- **Select all and drag:** select all clips in a media folder (click one, cmd+a) and drag them to the timeline. They land in name order, so name the segments C01, C02….
- **Bake audio into each segment.** Pre-cut segments **with their audio embedded**. A separate song dragged onto the audio lane landed 0.1 s late, and dragging couldn't fix it. When cutting a song into segments, slice it sample-exact (1600 samples per frame at 48 kHz/30 fps) so it plays back seamlessly.
- **Text layer:** Text › "None" style, typed through app_type on the AXTextArea, Classic font, size field (click the digits, app_type focused with overwrite), Effects › Soft Shadow. Move it with a slow full-screen drag (mouse down, several moves, mouse up). The background drag doesn't move it.
- **Auto captions:** CC › Generate captions › the plain small one-word template (row 4, column 1). Then set the size to 20 with "Apply to track" on. Then transcript › Replace: "." → "", "," → "", "?" → "".
- **Export:** use **File › Export project** from the menu, because the toolbar Export button sometimes misses. The output is 1440×2560 HLG.
- **Learn from the user's own Edits re-edit:** read `~/Movies/Edits/Libraries/*.bsledits/Projects/<id>/Timeline.db`, table `timelines.composition_data`, which is JSON. Each element has inPoint, outPoint and startTime; map `sourceMedia.id` to file names through `Media.db` `media_assets.name`.
- **Write an Edits timeline directly (exact, no clicking)** — tested 2026-11-16 on "would you slap your boss for...":
  - Project names are in `Library.db` `project_refs` (Project.db's own name can be stale). Text layers are elements on a `trackType: "overlay"`, `timelineBehavior: "free"` track; copy a plain one (`content.text._0` with `text`, `style.fontFamily/fontSize`, `effectTypeRaw` e.g. `text_soft_shadow`, `transform.position` in px from frame centre, y down). Times are `{value, timescale}` (600 works).
  - **Quit Edits first** (`osascript -e 'tell application "Edits" to quit'`), write, then `open -a Edits`.
  - **Store `composition_data` as a BLOB** (`json.encode('utf-8')`). Writing it as TEXT made Edits say "Unable to open project … may be corrupted".
  - **Back up the whole project folder including `-wal`/`-shm`**: the live data sits in `Timeline.db-wal`; restoring only `Timeline.db` gives an empty DB. Builder: `babi-copy-format/scripts/build_slap_edits.py`.
  - Size calibration, IGUIBetav9-Heavy: **20** ≈ the reference's IG-native caption (2 lines, second line ~66% of frame width); 30 was 1.5× too big and wrapped to 3 lines. Position y +40 → caption centre ~51% down.
- **Edits captions, tested 2026-11-14 ("Evan Genia Run - Edits captions", next to "- FCP captions" for comparison):**
  - Import with **File › Import Media** from the menu (cmd+shift+G a full file path, then Return twice). Wispr Flow's floating window blocks clicks on the Import button.
  - Captions › Generate captions (All audio, Auto-detect). Pick the bold one-word template (Captions › All, row 2, middle). It shows one word at a time.
  - **Fix the transcript in Captions › Edit:** each line is an AXTextArea. Use `app_type` with mode=replace on its element_index; the result echoes the old text, which confirms you're on the right line. **Re-run `app_ax_find` after every scroll, and map indices by y-position**: one batch hit the wrong lines because the first index belonged to the line above. Retyping each line removes the punctuation and fixes the mishearings in one pass. Edits mishears Babi as "Wood Bobby", Gen as "Jay", Genia's as "Jen is", and "Oh" as "How?". Replacing a line with an empty string blanks a noise caption ("Whoa").
  - **Style matched to the FCP captions:** Style › Capitalization **AA** (all caps), font size **26 pt** (about the FCP width; 36 pt was ~66% of frame width), Effects › **Black Offset** for the outline look. Apply to track is on by default.
  - **Header text:** Text › None at the playhead, then type the lines with `app_type`. In the font size field, double-click the digits, type, and press **Tab**. Return doesn't commit, and it starts playback. Use 17 pt. Drag the box in the viewer with `app_drag` (several path points) to about 20% from the top and centred, then Effects › Soft Shadow. Stretch the clip's right edge to the end of the hook.
  - Final Cut's File › Share is blocked for Claude, so Babi exports with ⌘E. Claude can do Export XML.
- **Focus traps:**
  - Wispr Flow's overlay, Final Cut holding keyboard focus, and Notification Centre swallow clicks and keys. Request access to Wispr Flow and Final Cut, or use `app_*` tools with element_index.
  - Never type while focus is unclear: a stray Space or letter acts as a timeline shortcut.

## Funny vlog style (ez.romo)
Use **babi-ezromo-style**: it holds all of Babi's v3–v5 notes, the builder and the helpers. General vlog rules from that work that apply everywhere:
- Caption his name **BABI** (whisper says "Bobby"). The uncle is **Genia**, nickname **Gen**.
- Keep text inside the Instagram safe zone (top 250 px, bottom 320 px, 120 px sides, right buttons x > 845 / y > 1130).
- **Captions are made in Final Cut by default** (Babi compared FCP and Edits captions on 2026-11-14 and chose FCP). Use the Edits recipe below only when asked.
- Iterate on Babi's own edit in place (Export XML → patch → re-import with Replace) instead of new versions.

## Copying a reference reel
When the user gives a reference reel, also use **babi-copy-format**: it measures the drop, cut rhythm and caption style and applies them. This skill supplies the vlog taste, folders and tools.

## Updating this skill
This lives in the same skills repo as the others (see babi-storytelling's "Updating this skill").
1. Edit SKILL.md with the lesson: numbers, before/after, which video it came from.
2. Add a changelog line.
3. Commit and push.

## Changelog
- 2026-12-25: stacked disabled voice lines on one timeline, song locked at the drop, film look, long narrated edit.
- 2026-12-24: calm cinematic edits from old FX30 footage (Babi loves landmark on the drop + himself with it at the end; line over a driving shot as the opening); calm-cine builder.
- 2026-12-16: new versions of his best road-trip vlogs from raw (keep his proven start; V2 same arc + unused moments, V3 same start + different vlog), new vlogs from never-posted days, whisper.cpp vs faster-whisper timing, first-word onset guard, hevc_videotoolbox, apostrophe-safe temp dir.
- 2026-12-02: Chad intro notes: no B-roll over talking clips, keep wrong-elevator moments, earlier take when its location fits the story order, caption_text for off-mic lines.
- 2026-11-30: unscripted vlog rules from Babi's No More Run V2 notes (random B-roll of him running alone, stacked proof screenshots gone by 4 s, karaoke captions, uncut).
- 2026-11-24: Babi's review of the Tony variants: no clips under 0.26 s (leftovers from flattened compound clips); builder asserts it.
- 2026-11-24: beat-matched trial-reel variants from Babi's Nov 22 Tony V1 (ideal-clock beat snapping, his ducking moves, loudness-matched second song, caption word rule); build_tony_variants.py.
- 2026-11-17: Babi's finish of the Day 17 run: RMS-check every edge (clip-start dead air, clipped word ends, lead-in "Yeah"), drop leftover fragments of replaced takes, no through-edits, 0.5 s tail at the end, captions approved.
- 2026-11-16: last take wins for any repeated line (also across clips); stranger moment kept whole; one-word Final Cut vlog captions (size 40, y≈1235); `build_day17_example.py`.
- 2026-11-16: write Edits timelines directly (blob, quit first, back up WAL), IGUIBetav9-Heavy size calibration.
- 2026-11-14: shared settings/tools moved to `shared/SETTINGS.md` (applies to all Babi skills).
- 2026-11-14 v0.7: ez.romo details moved to babi-ezromo-style; Final Cut captions are the default.
- 2026-11-14 v0.6: Edits auto-caption recipe tested end to end (transcript fixes via AXTextArea, caps, 26 pt, Black Offset, header).
- 2026-11-14: projects always Rec. 709 (sequence format colour space).
- 2026-11-14 v0.5: IG safe zone (Babi's overlay), smaller 40/48 captions capped at 590 px, header below 250 px, no tracker, iterate in place with Replace.
- 2026-11-14 v0.4: Babi's v4 edit — fewer SFX, music −19 dB, yell ramp timing, slow-mo on a clip's last shout.
- 2026-11-14 v0.3: Babi's v3 notes on the ez.romo-style Evan Genia Run (hook, Babi/Gen captions, smaller width-capped captions, pitch off, 0.4 s dead-space cuts, yell ramp, which SFX stayed).
- 2026-11-14 v0.1: split from babi-storytelling. Run vlog rules from the Nov 11 re-edit, Edits recipe and captions, 2TB folder layout, selects timeline (Evan Genia Run), cake surprise cut, reference-reel versions.
- 2026-11-14 v0.2: Final Cut version trap (12.4 library vs 12.3 on macOS 26) and the new `Fall26 FCP12.3` library. Evan Genia tight cut v2: 92 s selects → 56.1 s.
