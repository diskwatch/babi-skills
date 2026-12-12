---
name: babi-trial-reels
description: Ariel ("Babi") playbook for Instagram TRIAL reels made from reels he already finished or posted, so Instagram doesn't treat the trial as the same video. Takes his Final Cut XML export of existing reels and makes light variants. For talking-head, story and panel-moment reels: reword the hook header slightly, nudge the captions a few pixels, change the length by a few frames, no music except walk-and-talk reels (which get a different song). For vlogs the variant can go further: reorder some clips, drop clips, swap B-roll. Use for "trial reels", "make trial versions", "post it as a trial reel", "so Instagram doesn't think it's the same", "variants of reels I already posted".
---

# Babi trial reels

**What a trial reel is:** a reel Babi already made (often already posted), re-posted as an Instagram trial reel. It has to look like the same reel to a viewer but not be a duplicate to Instagram. **Change as little as possible; never re-edit the story.**

Read `~/.claude/babi-skills/shared/SETTINGS.md` › Core rules first (header placement, levels, songs).

## Input
Babi exports the finished projects from Final Cut: File › Export XML, usually as the newest `*.fcpxmld` in `~/Downloads` (`Info.fcpxml` inside). Copy it into the scratchpad. **Never edit his export in place.** List what's in it (project names, header text, songs, which clips are walk-and-talk) before planning.

## Talking-head / story / panel-moment reels (approved by Babi, Laurier, 2026-11-30: "everything you did was good")
Do all four to every reel, and vary the amounts between reels:
1. **Hook header: reword it slightly; same meaning, same layout.** Swap a word or two and keep the line breaks and the length. Examples:
   - "$100 a month changed how / I think about money" → "$100 a month changed **the way** / …"
   - "we lost a third of our / company over AI" → "we lost **1/3** of our / company **because of** AI"
   - "POV: ur back at Laurier / getting flashbacks" → "POV: **you're** back at Laurier / **and the flashbacks hit**"

   Never give away the payoff (core rules). If a reel has no header, leave it alone and ask Babi whether to add one.
2. **Captions: nudge every caption title a few units**, dy ±8–10 and sometimes dx ±3 (Basic Title Position units), a different pair per reel. Subtle on purpose. Don't touch caption size, font or timing, the header position, photo pops or B-roll.
3. **Length: change it by 4–12 frames at the very end.** First run `scripts/tail_probe.py` (it prints a frame-by-frame loudness map around each cut):
   - **Quiet after the cut:** extend the last clip into the quiet, stopping ≥ 2 frames before the next speech.
   - **Speech starts right after the cut** (a sliver of the next word is already in): trim those frames instead (Calculus Professor: −4 f).
   - **Speech runs straight through the cut:** extend ~6 f with `fade: true`, which fades the dialogue over the added frames (AI Line in the Sand).
   - Check there's source room left in the clip.
4. **Music:**
   - **Seated, panel and to-camera reels:** no music. Remove the song bed and keep the SFX (pops, dings, booms).
   - **Walk-and-talk reels** (Stu walking campus, vlog-style stories): a **different song** from the one the original used. Pick from `Babi NR Content/Songs/` (STORYTELLING › Jack Style, Other Emotional, CINEMATIC…) and vary it across the batch.
   - Start the song past its intro, measured with per-second loudness: e.g. Timeless (Instrumental) gets going at 24 s, Pluto Projector at 12 s.
   - Level it about 12–15 LU under the speech: loud masters around −19/−20 dB (In Motion, Timeless), quieter ones −13/−15 dB (Pluto Projector, Green Onions).
   - The song runs to the last frame with a 1.5 s fade.

Projects get renamed `… TRIAL` (in place of `V2`) with new uids, so importing never overwrites the originals.

## Vlogs (more freedom)
For vlog reels (run vlogs, day/friend vlogs, babi-vlog-reels / babi-ezromo-style content), a trial can change more, as long as the vlog's hook and payoff stay:
- Change the order of some middle clips.
- Drop a few clips entirely.
- Swap in different B-roll from the same day (`shared/BROLL.md`).
- Plus all of the light changes above (header reword, caption nudge, length, a different song).

Do this by hand in the XML (or rebuild with the vlog skill's tools), not with `trialize.py`.

## How to run it
```bash
S=<scratchpad>; cp ~/Downloads/<export>.fcpxmld/Info.fcpxml $S/orig.fcpxml
python3 ~/.claude/babi-skills/babi-trial-reels/scripts/tail_probe.py $S/orig.fcpxml   # plan end_frames / fade
# write $S/plan.json (format in trialize.py's docstring; worked example: examples/laurier-2026-11-30.json)
python3 ~/.claude/babi-skills/babi-trial-reels/scripts/trialize.py $S/orig.fcpxml $S/plan.json $S/trial.fcpxml
xmllint --noout $S/trial.fcpxml
```
Then check, for every project:
- The spine still ends on the sequence end.
- No connected item runs past the end.
- The song (if any) spans to the last frame.
- The header text is the new text.

Save the output as `~/Downloads/<Event> TRIALS.fcpxml`, plus a copy in the event's `XML/` folder. Babi imports it with File › Import › XML.

Report back with a table of old → new header per reel, the caption nudge and length change, and the songs. Flag any reel without a header.

## From his finished MP4s, no Final Cut (yap reels, Babi 2026-12-11: "two trial reel versions of each… change the caption a little bit, change the song on some of them, and maybe edit something small")
Use this when only his exported MP4s hold the final edit (he added B-roll after his last XML export) or Final Cut's save sheet
can't be driven (computer use refuses to click Save on Final Cut's Export XML / Share sheets: it can't verify the target).
Output goes next to the finals: `Exports/<Category>/<Mon YYYY>/Trial Reels/<Mon D Title> TRIAL 1|2.mp4` + `README.md` (changes + new post captions).
Yaps are seated to-camera reels but **keep a song** (he asked for song swaps; his yaps all have one): TRIAL 1 keeps his song,
TRIAL 2 gets a different one.
```bash
T=~/.claude/babi-skills/babi-trial-reels/scripts; P=~/.claude/whisper-venv/bin/python
# 1. dialogue without the song: rebuilt from the source clips of his last XML export, each piece placed by cross-correlation
$P -I $T/rebuild_audio.py <his export Info.fcpxml> "<project>" <final.mp4> <his song.mp3> <song in s> <scratch>/<id>
#    check it word for word: transcribe <scratch>/<id>/dialogue.wav and diff against the final's transcript (all 5 matched, Dec 11)
# 2. one job per trial (examples/yap-dec9-*-trial1|2.json), then
$P -I $T/build_trial.py <job.json>
```
- **TRIAL 1:** his exact mix; 1.04 punch-in (`zoom_cy` 0.45 keeps the header), `grade: warm`, +6–10 frames (last frame held, audio fades over 0.4 s).
- **TRIAL 2:** rebuilt dialogue + a new song from `Songs/STORYTELLING/` (start past the intro), `grade: cool`, +4–12 frames,
  and the **header reworded in place** (`header_patch.py`): the old header is painted out with a clean plate of the wall (median
  of later talking-head frames) and redrawn in Helvetica Neue Bold with outline + shadow, calibrated on the old text (re-rendering
  the old wording matches his to the pixel). Only where the header sits over the talking head; if it runs over B-roll (First
  Run Club, Social Anxiety) keep the header and use a 1.03 punch-in instead.
- **Song level:** match his song in the dialogue gaps, not by file loudness: matching file RMS came out 1.3–2.2 dB hot on all
  five (Dec 11), so measure music-in-gaps on his final vs the trial and trim (`song_trim_db`).
- His yap finals have no detectable pop sounds (matched filter < 0.35), so TRIAL 2 has none either.
- Rewording examples (Dec 11): "…2 seconds after hearing it" → "…after they say it"; "…strangers every day" → "…every single
  day"; "How much money I actually make with social media..." → "How much money I really make from social media...".

## Bigger trial cuts (Babi, 2026-12-12, car talking heads: "should be edited quite differently… exclude a part of a clip and make sure it still makes sense")
When he asks for this, go past the light changes. First used on four reels, his verdict is pending:
- **Drop one part and read the remaining script aloud:** Franklin opens on "Let's say you wanted somebody to like you more" (intro gone, the effect is named later);
  Zeigarnik loses the open/closed loops aside, "resulting in a state…" and "I'm 21…"; Better Place loses "my little piece… my platform".
- **Or open on a different line:** Prophecy starts on "I hear people every single day…", Better Place on "There was a guy who just walked by…".
- Plus a reworded header, a different song (from ones he already uses), different photos, new punch-ins (1.06-1.18) and captions ~30 px lower.

## Updating this skill
Same repo as the other Babi skills (see babi-storytelling's "Updating this skill"). Add the lesson with numbers and which reel it came from, add a changelog line, then commit and push.

## Changelog
- 2026-11-30 v0.1: from the 12 Laurier trial reels. Header rewording, caption nudge, ±4–12 f end change, music off except walk-and-talk (new song). Vlogs may reorder, drop clips or swap B-roll. Babi approved the whole Laurier batch.
- 2026-12-11 v0.2: trial reels straight from finished MP4s (yap reels): dialogue rebuilt from source for song swaps, header reworded in place, punch-in/grade/length; songs kept on yaps (Babi asked).
- 2026-12-12 v0.3: bigger trial cuts for talking heads (drop a part, new opening line, new photos and song).
