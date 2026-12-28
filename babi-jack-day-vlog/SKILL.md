---
name: babi-jack-day-vlog
description: Ariel ("Babi") playbook for day-in-the-life vlogs in the style of Jack Nauseef (@jacksdayinthelife) - a getting-ready hook, then the day as a fast montage where every clip carries a card with the real clock time it was filmed plus a short funny label ("2:36 pm / Donut break", "3:38 pm / Rejection"), place names popping in with a pop, a "POV:" header, his song, and a short talk at the end. Built from Babi's own re-edit of the Dec 19 2026 Montreal birthday half marathon ("Birthday 22K"). Use for "Jack style", "jacksdayinthelife", "day in the life", "time cards / timestamps on every clip", "my day as a 22 year old", or a run/trip day told in clock order. Pair with babi-vlog-reels for folders, ingest and transcription.
---

# Jack-style day vlog (time cards)

Read `~/.claude/babi-skills/shared/SETTINGS.md` first, then babi-vlog-reels for folders/ingest. This skill is the format and Babi's taste for it. Worked example: `Fall26/Media/Vlogs/Dec 19 Birthday Vlog/` (his exports in `XML/Babi exports/`).

## The format (measured on Jack's DXPX3xYkVbc 25M, Dg5tsXFyzKD, Dgvx1gSSrn-, DgIMcYUxvHP)
- Hook ~5.5 s, getting ready, two-line white caption; then the day as ~0.9 s shots; then a message to camera.
- **Clock-time cards** on every activity: "6:38 am" over a short label, held for the whole activity.
- Song in all four: **Lil Uzi Vert - What You Saying** (`Babi's 2TB/Songs/new/`). Jack's mix: reel t = song t − 4.105 s, drop at reel 14.1 s.

## What Babi kept from my first cut, and what he changed (87.4 s → 59.3 s)
- **Short.** About 60 s. He cut my 24 s sit-down "why I do this" speech entirely and ended on the 13 s dusk talk (done, legs like jello, dinner).
- **Open on getting dressed, very fast:** 8 cuts in 3.3 s (0.23-0.9 s each), the POV header + place pops over them. Then his premise line to camera (the clearest take: "I'm in Montreal. Today's my birthday... running 22 km"), not my one-liner hook.
- **An explanation over its visual:** the friend explaining the route = Magnetic Mask cut-out (scale 0.63, low in frame) over a screen recording of the route map (scale 1.27), her audio +9 dB.
- **Punch-ins on a static wide shot:** 1.4x -> 2.6x -> 4x across three cuts (statue).
- **Song flat at −15 dB** for the whole reel from song 6.89 s, not ducked and not drop-synced.
- He dropped shots that repeat a beat (a second stairs shot, a second McGill shot). Every card still had to match its shot.

## Captions (final values from his export)
| Element | Style | Position (Basic Title) |
|---|---|---|
| Header | "POV: running a Montreal / Half Marathon" (2 short lines; he shortened mine), Helvetica Neue Bold 36, white, black stroke −2, shadow | `0 385`, 0 to 5.47 s |
| Places | "📍 Old Port", "📍 McGill", "📍 Mount Royal": Bold 34, white, shadow, no stroke; each pops in (scale 0.5 → 1.12 → 1 over 6 frames) on a dressing cut | `0 -132` / `0 -192` / `0 -252` (low, over the body; higher covered his head) |
| Time cards | "1:42 pm⏎Start Half Marathon": Helvetica Neue **Medium 28**, white, shadow, no stroke | **`-2.27 -129.6`** on every card (his "New friend" position, applied to all) |
| A custom card | "1:05 pm⏎Local route recommendation" over the map: Medium 32 + black stroke −2 | `15.9 -158.8` (he placed it himself; leave custom ones alone) |
- **Times are real:** each clip's `com.apple.quicktime.creationdate` (or file mtime). Never round or invent. A clip shown out of order (the map, filmed earlier) gets a **rewinding clock**: 2-frame titles stepping back to its real time, with a record scratch at −10 dB.
- **Place names from GPS** (`com.apple.quicktime.location.ISO6709`, includes altitude). It caught that the "stairs up" clip he remembered was really the stairs down (3:28 pm, 50 m below the summit) and found the real climb.
- **Labels are his voice: short, funny, honest.** My → his: "Bagel break" → **"Donut break"**, "Stairs up Mount Royal" → **"Almost die on stairs"**, "The summit" → **"Finally summited"**, "Stairs back down"/"Trail run" (sliding on snow) → **"Is this cheating?"**, "Done" → **"Finally done"**, failed high five → **"Rejection"**, the departure → **"Start Half Marathon"**. He kept: New friend, Old Port, Old Montreal, Halfway: 11 km, McGill, Mount Royal, Chalet du Mont-Royal, Descent.
- **Start a card on the moment it names:** "Rejection" began on the shot before the runner passed; he wanted it on his "Nope" (1.8 s later), with no card for the gap.
- **No card over the premise talk at first;** he then asked for "<departure time> / Start Half Marathon" across it (3.30-11.53 s). When he gives times like "3:09" or "11:16", they are **Final Cut timecode, seconds:frames** (3 s 9 f = 3.30 s), not clock times.

## Never round-trip a project with a Magnetic Mask (Babi, Dec 21: "every time you change … just captions … the mask gets fucked. Don't touch it.")
- Final Cut exports Magnetic Mask as a bare `<filter-video name="Magnetic Mask"/>`: **the mask itself is not in the XML.** Any Import › Replace of that project brings the mask back empty, however carefully the XML is patched. His final had 4 stacked Magnetic Mask filters (3 disabled) from redoing it.
- Before patching his export, grep it for `Magnetic Mask` (or other analysis-based effects: Object Tracker, Cinematic). If present, **don't send a Replace XML.** Give him the values to set in Final Cut (or, if he asks, set them in his open project on screen), or put the new items in a separate XML he copies from.
- His final time-card position: **`-2.29 172.2`** (above the chest, set on "1:42 pm / Start Half Marathon", to apply to every time card except the custom "Local route recommendation" at `-2.14 -37.2`). Speech captions stay at `-2.27 -222`.

## Speech captions (always, Babi Dec 21: "add really simple small … captions for what I'm saying. You forgot to do that.")
- **Every spoken line gets a caption**, his and anyone else's he kept (Kat's route line). The time cards don't replace them.
- **Style = his talking-reel default (Collins):** lowercase, no punctuation, ≤ 4 words / ~24 chars, Helvetica Neue **Bold 28**, white, soft shadow, no outline, no karaoke. One fixed height **under the time card**: Position `-2.27 -222` (time cards at `-2.27 -129.6`).
- **Write the phrasing by hand** (how he'd say it: "made it to the old port", "more than anticipated", "kind of messed up the route"); a greedy word-count splitter gave "than / anticipated kind / of messed up". Times come from `scripts/speech_words.py` (each spine clip's window of its own RAW medium.en transcript, mapped to project time, compound clips included).
- **Each caption lives inside one clip:** a phrase crossing a cut is split into two titles with the same text; it never runs past the clip its last word is in (tails spilled onto the next shot). Leave out background strangers and dressing-room chatter; drop words a re-transcription can't confirm ("five").

## Sound
- **Pops = his usual one:** `Sound FX/click and keyboard/Censor sound __ … Pop sound … .mp3`, source 0.997 s for 0.12 s. He set it to **−19.2 dB** on lane −1. Babi on the "10 Pop sound effect" mp3 I tried first: "They sound horrible. I've never used those before... Use what I've done before." Only SFX he has already used; check the skills' SFX lists before picking.
- No pop on the header.

## Tools (`scripts/`)
- `build_first_cut.py`: first cut from raw (shots on the song's beats, cards, song at Jack's offset, preview render + FCPXML). Babi rebuilt most of it, so treat its output as a rough cut.
- `add_captions.py <his Info.fcpxml> <out> <event_dir>`: adds header, place pops, time cards, rewind and SFX to **his own export**. Everything else stays byte-identical (it checks), so Final Cut offers Replace on his project.
- `patch_positions.py`: copies one card's position to every later card and adds a card from a clip's start. Edit the names in it for the next reel.
- Workflow for each round of notes: he exports XML → copy it to `XML/Babi exports/` → patch → validate against `FCPXMLv1_15.dtd` (in the Final Cut app) → prove "only captions changed" → give the file:// link.

## Run-club day vlog (Dec 27 Golden Run "Best Of", Babi's re-edit, 2026-12-28: 51.1 s -> 47.1 s)
- **Opens on the proof, not on him talking:** 1.3 s wide of the whole crowd warming up with "POV: Hosting the biggest / run club in Oakville" (size 30, `-3 258`). He dropped my "goooood morning" clip and the "what it's like to host…" header.
- **He cut the whole outfit breakdown** ("what are you wearing", labels, pops) and the joke cards Stampede, Free therapy, Screensaver, "Run club, no run".
- **Scenery and crowd shots get no card.** Three cuts of the same runners' path shot, two by the water, two of people standing: empty screen, song up at -1 dB. Cards only where something happens.
- **Added a real message in the middle:** "go and say hi to a stranger today, go make someone's day better" (3.3 s, the longest shot before the ending).
- **Ending = a fresh selfie thank-you filmed the next day** (9.6 s), song down to -21 dB under it. He swapped the song for a Christmas one (Happy Xmas).
- **Labels, mine -> his:** "Losing it" -> "Losing my mind", then a callback "Losing my mind part 2"; "On a Sunday??" -> "On a Sunday morning"; "Legend" -> "Tony, my GOAT"; "Met Molly" -> "Meet dog"; "New friend" -> "Finally met Jaber"; "Shots" -> "Post run, Panchita Cafe". Plus "Fire me up", "Don't take yourself too seriously", "Go make a difference". First person, warm, names people; one card can run over 2-3 cuts of the same moment ("Hugging").
- **Heights: he asked for both a little higher.** Time cards `0 -129.6` -> `0 -95`, speech captions `0 -298`/`0 -222` -> one height, `0 -210`. On a close-up selfie the card goes above the head (`0 340` to `0 395`), never on the face. (Built by Claude, his verdict pending.)
- Clear his 1-2 frame leftover titles when patching his export.

## Changelog
- 2026-12-28 v0.4: run-club day vlog from Babi's Dec 27 Best Of re-edit (crowd-first opening, no cards on scenery, his labels, higher captions).
- 2026-12-21 v0.3: Magnetic Mask doesn't survive XML import, so no Replace XML for such projects; his final time-card position.
- 2026-12-21 v0.2: speech captions on every spoken line (Collins style, under the time cards), hand phrasing, split at cuts.
- 2026-12-21 v0.1: from the Dec 19 Birthday 22K (Montreal): Jack's format, Babi's re-edit, his labels, caption positions, his pop.
