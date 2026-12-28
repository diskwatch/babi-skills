---
name: babi-simple-reels
description: Ariel ("Babi") playbook for simple Instagram reels. These are one person talking to camera with a single message: a promo, an announcement, a tip, a CTA ("Black Friday" style). The work is picking the best take of each line from many retakes, cutting it very tight, adding a hook and bold one-word social captions, and building it as a Final Cut timeline (or in Edits). Use for "make a reel of this", "cut this promo", "best takes + captions", "Instagram reel from these takes". Not for storytelling recaps with B-roll bursts (babi-storytelling) or personal vlogs (babi-vlog-reels). Combine with babi-copy-format when the user gives a reference reel to copy.
---

# Babi simple Instagram reels

**Shared settings and tools: read `~/.claude/babi-skills/shared/SETTINGS.md` first.** It covers Rec. 709 projects, the Instagram safe zone, caption geometry, working on Babi's own edit in place with Replace, Final Cut import gotchas, and the helper scripts. It applies to every Babi skill.

A simple reel is one speaker and one message, usually 30–60 s, made from takes shot with a producer. Every rule here came from the user correcting Claude. Add new lessons with numbers, then commit and push (see the end of this file).

> If the reel TEACHES (numbers, a framework, "how we made $320k"), and especially if photos or a whiteboard zoom are wanted, use **babi-knowledge-reels**. The Black Friday reel became "Black Friday Reel - Knowledge".

## Rules (from the Black Friday reel, Nov 12)
1. **Edit in Final Cut, not as a rendered file.** The user rejected an ffmpeg render, so build an FCPXML. Media and library details are in babi-storytelling's "Where things live" (TME library, `/Volumes/4TBSSD_4/Babi NR Content/Media/OFFICE/<Mon D Topic>/`, XML in `…/XML/`).
2. **Use the best take of each line.** Read the whole transcript; producer sessions are full of retakes. Take the last clean one, then re-transcribe each chosen take on its own to catch hidden restarts.
3. **Skip takes where the speaker laughs or stumbles,** even if the words are right. For example, the "packaged it" take at 668 s was out for laughing, and the 454 s take was out for a stumble ("plans of our software"), replaced by the take at 422.8 s.
4. **Cut very tight:**
   - Start the reel on its first content word; drop "Okay" and false starts. **Keep a joining "But" or "So"** when the line continues the thought ("But I'm not exactly traditional", "So a few weeks ago…": Babi restored both on Laurier Video 1 and Video 2, 2026-11-27).
   - **One take per file:** whisper's first word runs ~0.5 s early, so cut the head to the 10 ms RMS onset minus 0.06 s. Babi trimmed 0.5–0.6 s of silence off 5 takes. Tails end 0.08 s after the decay; he trimmed 0.18–0.30 s off 7.
   - Cut every pause of about 0.1 s or more, including inside lines.
   - Leave no silent holds.
   - Whisper's word ends run long, so find the real end in the 10 ms RMS energy and keep a trailing "s".
5. **Open on the hook.** The first line should be the most striking claim or number, not "Hey guys".
6. **End on the CTA** if there is one (for example, IMG_0087 7.0–11.6 s for Black Friday), then cut out right after the last word.

## Product skits (a short scene that sells a product or site) (Babi, 2026-12-01, Grade My Sales Page)
Short skits that exist to sell one product: e.g. someone asks "Stu, are you on the phone?" / "Dude Stu, what are you doing?" and he turns
to camera: "I was just telling them about this tool… you put in your URL and it grades your sales copy…". 12 takes in, 5 reels out (Dec 1, plane, `Media/TRAVEL/Dec 1 Stu Tool Skits`).
- **No music.** Babi took the songs off all five ("for all the skits do no music"). Dialogue at 0 dB, the room tone is enough. Pops stay (−16 dB).
- **The header is about the product, never the person or the scene.** Before → after:
  "Caught Stu on the phone mid-flight" → "This tool grades your sales page"; "POV: you sit next to Stu McLaren on a plane" →
  "What grade would your sales page get?"; "The tool Stu won't stop talking about" → "Find out what's wrong with your sales page".
  Still a setup, not the full pitch (core rule 4).
- **Show the product as it's named, in the order you'd use it.** Screenshots of the real site (Babi provides them) pop on the words:
  the site name or "URL" → **the browser URL bar with the address**; "put in your URL/website" → the form with a link typed in;
  "click the button" / "goes through your copy" → the loading/"reading your page" screen; "grade / best practices" → the results;
  "suggestions / what to change" → the fixes list (hold ~3 s). One screenshot per step, a different one each pop.
- **One take = one reel.** Each retake is a complete skit; keep the take continuous (no punch-ins, `min_pause` 9 in `fp story`), start
  ~0.4 s before the opener line so the camera swing is in, end on the last word. Pick the last clean take per opener; skip takes that
  misname the product (2224 said "creates" for "grades").
- **Layout when the speaker sits low** (window seat, face at y ≈ 880–1300): screenshots in the top band (top edge y 250, ≤ 430 px tall,
  ≤ 640 px wide, centre y ≈ 470), header only until the first screenshot (it would run across it), karaoke captions on the chest
  (`cap_ty` −5.6 ≈ y 1440). Same idea as the heytony.agency reference (instagram.com/p/DgaBsT3BJGK).
- Domains are spelled out in captions: "grademysalespage.com" (fp PROPER map), yellow.

## Captions (default for these reels; still confirm with the user)
> Run-club promos use small plain captions instead (Babi, 2026-12-27). See "Run-club promo with a friend".
- One word at a time, **Avenir Next Heavy, all caps**, white with a black outline and a soft shadow, just below centre.
- **Numbers and key words in yellow.**
- No punctuation.
- Black Friday had 172 Basic Title captions.
- **Final Cut title gotchas:**
  - `font` must be an installed family ("SF Pro" silently becomes Helvetica at the wrong size).
  - `strokeWidth` must be **negative** for fill plus outline.
  - `shadowOffset="5 315"`.
  - The Basic Title uid is `.../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti`.
- Avoid one-frame overlaps between consecutive captions (the Black Friday v1 had 15). Make each caption end exactly where the next starts.
- If built in **Edits** instead: CC › Generate captions › the plain one-word template, 20pt, "Apply to track", then Replace "." "," "?" with nothing.

## Music and SFX
- Ask. Default to none, or a quiet bed at about −13 dB flat. Songs are in `/Volumes/4TBSSD_4/Babi NR Content/Songs/`.
- Use a pop or ding only on a big number or reveal. The sounds and levels are in babi-storytelling.

## Workflow
1. Copy the takes to the SSD media folder.
2. Probe them: HEVC 10-bit HLG, vertical.
3. Transcribe with medium.en word timings.
4. Write a line list: hook → points → CTA, with the chosen take and the in/out for each.
5. Build the FCPXML: talking head on the spine, captions as titles on lane 1, music on −1. Import into TME under a new project name, never overwriting the user's.
6. Verify:
   - Render the cut audio and re-transcribe it to confirm no clipped words.
   - Check caption frames in the viewer (Control-P plus a timecode).
   - Report what you checked.
7. The user exports with ⌘E; Claude can't press Share. Exports go to `/Volumes/4TBSSD_4/Babi NR Content/Exports/OFFICE/`.

## Updating this skill
This lives in the same skills repo as the others (see babi-storytelling's "Updating this skill").
1. Edit with the lesson: numbers, before/after, which reel it came from.
2. Add a changelog line.
3. Commit and push.

## Collab ticket reel (Sage $47, Stu + Bari, Babi's V4 re-edit, 2026-12-03)
- **Keep the context words even when they repeat.** Claude cut "the same way [today as they did in January]"; Babi put it back ("you need that context") and asked for B-roll over it instead.
- **Hook: slow zoom-in** (keyframed scale) on the first line, then a 1.12 punch-in on the payoff half ("you lost money this year").
- **Pick the take that sounds clean over the one with the exact script line:** he swapped the "$47" take (mic sounded off) for "We are charging for this… 100% goes directly to charity" and put the price on screen instead ("$47 / helps build schools in Kenya", then "100% to Village Impact" on "directly to charity").
- **"We used to host the biggest in-person events" → big-stage photos** (huge crowd + screens), then her own camera pan on "now it's all virtual". No B-roll on "I changed almost everything".
- **A song even on a "raw" brief:** he added Miss Alissa (Jack Style) at about −16 to −22 dB with keyframes.
- **Captions after he re-cuts: re-transcribe each cut piece** (not the raw take's word times), or words at the cut edges drop ("If", "This", "virtual").

## Speaker interviews (Sage Day 2, Katelyn Bourgoin, Babi's re-edit, 2026-12-04)
- **Open on their intro.** Babi put her "Who are you and what do you do? I'm Katelyn Bourgoin and I help…" clip (IMG_2674) in front of the Q&A, header over it, and asked for captions on it. Claude had left the intro out ("you totally missed that").
- **Get the name right:** whisper heard "Katelyn Burglane" and "Caitlin Burgoyne". The real spelling was on the event's speaker wall behind them (crop a full-res frame). Check the brief, the wall or the lanyard before you caption a name.
- He took the song off this one (two people talking in a noisy room).
- A second version can add their other answers from the same sit-down at the end (V3: + "where's our role now", 63 s).

## Run-club promos (Golden Run Promo V3, Babi's posted edit, 2026-12-05)
- **Header = the event and the date, not a question.** "Oakville, who's running with us this Sunday?" → "Oakville Run Club / Sunday, Dec, 6th!!".
- **B-roll must be sharp.** He swapped the first shot (IMG_4918, 1280×720 iPhone clip) for a wide street of runners: "a little bit low quality". Check resolution before picking (`ffprobe`); skip 720p sources when a 1080p/4K shot of the same moment exists. Real run-club footage lives on Babi's 2TB (`Fall26/Media/Vlogs/<date> …/B-Roll`).
- **He swapped the George St crossing for the crowd gathered in the square** on the meeting-place line: show the people, not just the corner.
- **End on the behind-the-scenes reveal that pays off the hook.** "If this room looks trippy…" now ends on a phone filming him in front of the screens ("Is that me shooting the video?"), 21 s → 31 s.
- Song: Walking On A Dream (his usual promo song) at −17 dB stayed.

## Run-club promo with a friend (Dec 27 Golden Run Promo, Babi's own re-edit, 2026-12-27)
Claude's V1 was 24.2 s; Babi's export is 22.7 s. Read this before the next run-club promo.
- **Captions: small and normal, one word at a time.** On the big Avenir Next Heavy caps with yellow words: "These look so AI… one at a time but way smaller and just like a normal font." Use Helvetica Neue Bold 28, white, lowercase, soft shadow, no outline, no yellow (the vlog speech captions Babi had just approved). This replaces the caps style for run-club promos; confirm before using caps on other promos.
- **Wide shots stay wide.** Babi took the punch-ins off or down (1.3x to 1.2x, 1.6x to none) so both people stay in frame.
- **Less B-roll:** 10 shots down to 6. Gone: the first pack shot at 1 s (their faces hold for 2 s first), two 0.43 s flashes (dog, santa hats) and Babi's own grin. Kept: the crowd, the pack, the hug, the thumbs up.
- **Header is about this run:** "Oakville Run Club / Sunday, January 3rd!!" became "Oakville Run Club / last run of the year!", lower on screen.
- **An unclear first word goes:** the quiet "this is" was cut, so the line starts on "only the start".
- Swapping captions inside Babi's own export: `build/patch_promo_caps.py` in the dec27-golden-run project (times from the cut's own audio, everything else proven unchanged).

## Changelog
- 2026-12-27: run-club promo with a friend: small plain captions (big caps "look so AI"), wide shots stay wide, less B-roll, header about this run.
- 2026-12-05: run-club promos: event+date header, no 720p B-roll, crowd over the place line, end on the BTS reveal.
- 2026-12-04: speaker interviews: open on the intro clip, name spelling from the speaker wall, no song.
- 2026-12-03: collab ticket reel lessons (context words stay, zoom-in hook, clean-audio take + price on screen, stage photos, captions from cut audio).
- 2026-12-01: product skits: no music, product headers (not the person), screenshots of the site on each step (URL bar on "URL"), one take per reel, top-band layout when the speaker sits low.
- 2026-11-14: shared settings/tools moved to `shared/SETTINGS.md` (applies to all Babi skills).
- 2026-11-14: projects always Rec. 709 (sequence format colour space).
- 2026-11-14 v0.1: split out from the Black Friday reel lessons (best takes, no laughing or stumbles, tight cuts, social captions, edit in Final Cut).
