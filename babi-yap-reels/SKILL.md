---
name: babi-yap-reels
description: Ariel ("Babi") playbook for "yap" reels in the style of creator Bitter (@bitterbuilds) — one tripod talking head at home with a relatable "you" hook or a dated confession, one named psychology concept, proof from his own life (run club), a kind one-breath closer. Covers writing and updating the scripts in his BABI CONTENT MASTERDOC (Google Doc), filming notes, the cut (last clean take, keep mini pauses), the sentence-case header, karaoke captions, photo squares vs full-screen B-roll of himself, the song, and PRE-BUILT KITS so a new talking head becomes a finished Final Cut project with one command. Use for "yap reel", "Bitter style", "talking head about a psychology concept", "script me a reel like Bitter", "pre-make the XML", new takes of a masterdoc script, or learning from his yap exports. For promos/CTAs use babi-simple-reels; for teaching with numbers or a whiteboard use babi-knowledge-reels; for trial versions of finished yaps use babi-trial-reels.
---

# Babi yap reels (Bitter-style talking heads)

Read `~/.claude/babi-skills/shared/SETTINGS.md` › Core rules first. Everything below comes from the five yap reels Babi
filmed on Dec 9 2026 and finished himself (exports: `Babi's 2TB/Babiontherun/Fall26/Exports/Yaps/Dec 2026/`), measured
against the scripts in his masterdoc and the XMLs Field Producer gave him (shoot `yap-dec9`).

## The gold set (Dec 9 2026, his finals)

| Reel | Length | Header (on screen) | Visuals he kept | Song (FCP level) |
|---|---|---|---|---|
| Forgetting Names (next-in-line effect) | 48 s | "Why you forget someone's name 2 seconds after hearing it" (0–9 s) | name tag, diagram, 2× full-screen run club crowd, brain, handshake; last 12 s clean | Harry Nilsson, One (instr.) −16 dB |
| Social Anxiety (no concept) | 65 s | "Can you solve SOCIAL ANXIETY" (0–7 s) | only his own footage, full screen: Stay Golden mural, Laurier selfie, run club crowd, city run, Oakville crowd | Hand Covers Bruise −11 dB |
| First Run Club | 38 s | "No one showed up to my first Oakville RC" (whole reel) | his own footage only: dark car selfie, dark Coronation Park, Nov 29 charity crowd (~11 s of 38) | Hand Covers Bruise −11 dB |
| Online Money (survivorship bias) | 63 s | "How much money I actually make with social media..." (0–8 s) | 2 in 63 s: Instagram profile screenshot, survivorship-bias plane; last 30 s clean | In This Shirt −21 dB |
| Liking Gap | 43 s | "Why I talk to random strangers every day" (0–6 s) | 5 photo squares (overthinking, barista, chart, two smiling, bench talk); last 12 s clean | Tame Impala, Loser (instr.) −12 dB |

## Writing the script (and the masterdoc)
The scripts live in the Google Doc **BABI CONTENT MASTERDOC** (id `1NfOz-6aAJKbpK6UJKUJl7hAHVd69Eom91-uCFpbFcrQ`; Tab 1 =
Bitter scripts, "Jadyn Breakdown" tab holds the 20 psych reels). The Drive connector can read it but **cannot edit it**
(file not made by the connector). Edit it with the Apps Script project "Untitled project" in his Drive
(script.google.com, already authorised for Google Docs only): put a function in the editor (monaco `setValue`), run it,
read the log. Heading-bounded section replacement worked for 9 sections in one run (Dec 11). Mark filmed scripts ✅ with the
**as-filmed words** (from the transcript of his final, not the draft) and pre-built ones ⭐.

Rules from what he actually said on camera vs the drafts:
1. **Length 38–65 s, median 48 s.** He talks ~3.8 words/s once pauses are cut (3.3–4.1): 145–255 spoken words.
2. **No timer, no challenge.** None of the five used one (the 40-names and 60-seconds-with-strangers challenges were never filmed).
   Real dates, places and numbers carry it: "On October 18th, 2026", "Coronation Park", "over 80 people", "just over 10,000
   followers", "a couple hundred dollars a month". Keep the timer for an Unprompted-style series only.
3. **Openers:** a "you" question about a feeling everyone knows ("You know when you meet someone and they say 'hey, my name is
   Sarah,' and two seconds later it's completely gone?"), or a dated confession ("When I was in my third year of university…").
   He added a pre-hook himself on the money reel: "This might make some people uncomfortable, but…".
4. **Concept early, then his proof.** Names the concept by ~6 s, then "For reference, I run a run club every single Sunday…" —
   he moved the run club line after the concept while filming. Then "what I find fascinating…" (Bitter's pivot, he kept it).
5. **Keep his live admissions:** "I'm literally looking down as I'm saying this", "I can't believe I'm saying this", "if I'm
   being honest". He adds them on camera; leave them in the cut.
6. **Closers are one breath and kind:** "Forgetting a name isn't awkward. Avoiding somebody because you forgot is." /
   "You make it exist first, make it good later." / "I just no longer let that fear make the decision for me." He may add a
   sign-off ("We're just getting started. I'll see you later"): keep it.
7. **No joke on-screen text.** None of the drafts' "On-screen text" lines ("rent: $0. dignity: negotiable") were used. The
   on-screen plan is one header + 2–6 visuals (below).
8. Check every study claim and visual. His names-reel diagram is titled "Serial Position Effect" (a different effect): flag
   such mismatches before he posts.

## The edit
- **Cut:** Field Producer `takes` decision, last clean take per line (babi-simple-reels rules), `min_pause` 0.5 (cut full
  silences, keep mini pauses — his ask), dialogue 0 dB.
- **Header:** white Helvetica Neue Bold 36 with the black outline (core rule 4), 2–3 lines at the top, **sentence case**, a
  setup or question, never the payoff. On screen **0–7 s** (he cut 4 of 5 to 6–9 s, ending where the first visual or the concept
  lands); whole reel only when it names the story ("No one showed up to my first Oakville RC"). His rewrites of mine:
  "Nobody showed up to my first run club..." → "No one showed up to my first Oakville RC"; "What actually helped my social
  anxiety" → "Can you solve SOCIAL ANXIETY" (caps on the topic); "How much money I actually make from 10k followers" → "How much
  money I actually make with social media...".
- **Captions:** karaoke (2–3 words, white, spoken word yellow) on the chest; they drop under a square while it's up.
- **Visuals: 2–6 per reel, all in the first ~60%; the closing third stays on his face.**
  - Internet photos, diagrams, screenshots → a **square/photo on the chest** (w 480–640, centre y ≈ 1280), 1.5–3 s, landing on the
    word that names it (name tag on "Sarah", chart on "liking gap", Instagram profile on "10,000 followers"). Licence + source in
    the event's `Photos/photo_sources.json` (Openverse API: `api.openverse.org/v1/images/?q=…&license=cc0,pdm,by,by-sa`; on this
    Mac Python needs `SSL_CERT_FILE` = the whisper venv's certifi bundle). A simple PIL card (study numbers, a curve) is fine.
  - His **own footage only full screen**, 2–3 s, only on a line that names a place, a time or a crowd ("standing in Coronation
    Park", "over 80 people", "every single Sunday", "a run club in Hamilton").
  - **He deleted:** every square of his own footage (9 squares across Round 2), photos of places only named (Harvard, Yale), a
    light bulb, "nice to meet you" card, and B-roll of himself the words didn't name (the money reel went from 8 visuals to 2).
- **Song:** one emotional instrumental under the whole reel from the first frame (Hand Covers Bruise ×3, Harry Nilsson One,
  Tame Impala Loser, In This Shirt — all in `Songs/STORYTELLING/Jack Style/`), about −11 to −16 dB in Final Cut. Vary across
  a batch. Pops: his finals have no audible pop sounds; don't rely on them.

## Pre-built kits (do the thinking before he films)
A kit = `kits/<id>.json`: script lines, header, song (+ level matched to Hand Covers Bruise at −11 dB), yellow words, and
visuals anchored to words (`line_has` + `word`). Kits live in this skill; the shoot is `yap-kits`
(`Babi's 2TB/…/Media/Vlogs/Yap Kits/`: `Photos/`, `XML/`, `Ready/`, `_pipeline/decisions/`).

```bash
FP=~/.claude/whisper-venv/bin/python; K=~/.claude/babi-skills/babi-yap-reels
# once per kit, before filming: a robot-voice placeholder take, so the whole edit exists and can be checked
python3 $K/scripts/yap_kit.py placeholder $K/kits/<id>.json "/Volumes/Babi's 2TB/Babiontherun/Fall26/Media/Vlogs/Yap Kits"
cd ~/Code/Claude\ Projects/field-producer && $FP -m fp watch yap-kits --once
# when his takes arrive (AirDrop → the event's _Drop, then the same watch --once):
$FP $K/scripts/yap_kit.py decide $K/kits/<id>.json yap-kits <his clip names…>   # last clean take per line, visuals attached
$FP -m fp build yap-kits "/Volumes/Babi's 2TB/Babiontherun/Fall26/Media/Vlogs/Yap Kits/_pipeline/decisions/<id>.json"
```
`decide` prints one row per script line (match ratio, clip, in–out) and `MISSING` for lines he didn't say. Then only judgment
is left: read the transcript for lines he added off-script (add them as lines), drop the MISSING ones, re-check 6–8 frames.
Rename the project to "<Mon D> <Title> V1" before sending (the kit name is "Yap Kit - …").

Kits built Dec 11 2026 (placeholder edits in `Yap Kits/XML/`, previews in `Yap Kits/Ready/`): `spotlight` (Script 6),
`lonely` (Script 16), `mere-exposure` (Psych Reel 2), `transparency` (Psych Reel 6).

## Car talking heads (Babi, Dec 12 2026, shoot `car-talks-dec12`)
Selfie talking heads in the car before the gym, many one-sentence retakes. His brief: "small caption at the top, add captions,
cut it up for the ones with multiple clips". His notes on V1:
- **Photo squares WITH a pop sound** on the things he names ("add some photos like small squares like we usually do with sound
  effects"), so the old "no audible pops" line doesn't hold here. 5 squares in a 56 s reel (person behind the concept, a simple
  diagram card, literal photos), w ≈ 420 centred y ≈ 1330 in a car wide shot (higher covered his face when he leaned), captions
  drop to `cap_ty_pop` −8.5 while one is up.
- **A repeated gag word ("Wrong… wrong") → keep ONE, his better take, cut tight** right after the setup line.
- Song: use any of the T7/4TB `Songs/` folders (he: "should be connected with all the songs"), not only Jack Style.
- Car selfie framing: captions `cap_ty` −3.5 (y ≈ 1515); the close-up hook clip sits low, check it.

**His re-edit of the car reels (Dec 12, V2 -> his export) and what he asked for next:**
- **Photos go ABOVE his head, not on the chest.** He deleted 4 of my 5 chest photos and moved the one he kept (Zeigarnik) to Position y 25.7
  (centre y ~466, 420 px). Size each photo to the gap between the 250 px band and his hat (about 270 px tall when he is close).
- **Captions never move for a photo** ("in case I want to delete the photos, I don't have to redo the captions"): one height for the whole reel
  (`0 -288` + `0 -3.5`). This replaces the `cap_ty_pop` drop above.
- Header ends where the first photo lands (he cut Zeigarnik 7.0 -> 5.9 s).
- He trims 1-4 s more than my V2: 0.4-0.6 s of silence at line heads, "Wrong" down to 0.4 s, the "like..." before a quote.
- Songs: he replaced all three of my picks with In This Shirt (-14 / -18 dB) and Loser (-9 dB).
- After he trims, rebuild every caption from the cut's own audio: leftovers ran over a second late, one line ("get outside") had none.

## Collins format (@collinsworks, Babi Dec 12 2026, shoot `collins-dec12`)
Babi: "do it in the style that Colin has been doing his stuff in". Colin = William Collins, @collinsworks; the masterdoc has the
full breakdown ("The @collinsworks Breakdown") and the Collins-style scripts (Reels 1-15, Psych Reel 1). Measured off his Pygmalion
reel (instagram.com/reel/Df0X9jotRrr, 34 s, 4.9M views) and built with `fp build` (decision keys in brackets):
- **Header:** the concept name in CAPS, one line, white Helvetica Neue Bold 36 (fit to 860 px) with the thin outline, centre y ≈ 570,
  plus **3 vintage cut-out pictures above it** (engravings, phrenology heads; ≈ 230 px tall, all the same scale, y ≈ 350, x 310/540/770). Off
  when the first photo lands (`header: {caps, y, until_photo, icons}`). Collins's sits higher (y 420); ours drops below the 250 px band.
- **Captions:** small lowercase white phrases, up to 4 words / 24 characters, no karaoke, no outline, soft shadow, one fixed height
  just above the photo. FCP Helvetica Neue Bold 28 ("expectations of you" = 475 px, like his). Never end a chunk on the/a/of/in
  (`caption_style: "collins"`, `cap_y`).
- **Photos:** one on the chest at a time, **back to back to the last frame**, each landing at the START of the phrase that names it
  and swapping every ~3-5 s (his: 9 in 34 s). Fixed height (his 395 px), centred, width from the aspect, ≤ 600. No pop sounds (none in
  his reel) (`photos: [{line, word, file}]`, `photo_h`, `photo_top`). This overrides "last third on his face" for this format.
- **Song:** his is Clavier, Every Living Breathing Moment = the Grant Steller piano cover in `Songs/STORYTELLING/Jack Style/`, from
  7.81 s, bed ≈ 20 dB under the voice. We ran it ~16 dB under (−11 dB in FCP) since Babi always turns music up.
- **Framing decides the height.** Wide bedroom shot (chin ≈ y 1000): captions y 1190, photo 1235-1605 at 370 px. A take that cuts
  between close and wide (chin down to ≈ 1230): captions y 1320, photo 1362-1662 at 300 px.
- Photos: Openverse + Wikimedia Commons (CC/PD only, logged to `Stills/photo_sources.json`); public-domain paintings work well for
  concepts (Friedrich's Wanderer for "small self", Caravaggio's Narcissus, Mazzanti's Pinocchio for "I'd be lying").
- **Babi's re-edit of both V2s (Dec 12, `XML/Babi final`):** what he changed, measured.
  - **Cut right at the sound.** Every line, the last one included: in ≤ 0.04 s before the first 10 ms frame above −42 dB, out ≤ 0.03 s
    after the last ("there were still some dead silences"). The reviewer's 0.15-0.8 s breaths (`line_tail`, `lead`, end tail) were what he
    removed: never add them. Use `tight_edges: true` (it reproduces his cuts within ~0.1 s per line). Narcissism 67 → 59 s, Small Self 43 → 40 s.
  - **Header icons bigger** (≈ +20-34%, one scale for all three) and the caps header **71 px lower** so they don't sit on it; on Small Self
    he deleted the caps header altogether. Chest photos: size and height untouched ("great").
  - He dropped "I'd be lying if I said I'd never done that myself" and the "But" before "the problem is…": cut softeners and lead-in "But"s
    that don't carry the point.
  - Photos on the noun (reviewer) stayed; he only re-timed them to his tighter cuts.

- **Dec 13 Tony Is Coming (run vlog with dialogue):** Babi asked for captions "in the middle, nice and visible"; my big karaoke
  captions (62 pt, yellow word, outline) were "not the caption I was looking for at all". He wanted the Collins captions:
  small lowercase white phrases (Bold 28, soft shadow, no outline, no karaoke), here at Position 0 0 (y 960). Default to
  Collins captions for his talking/vlog reels unless he asks for karaoke. Unclear words: re-transcribe the RAW clip yourself
  ("8 am on a Sunday" had come out as "Hey there, I'm on a Sunday").

- **Dec 13 four psych reels (transparency, bystander, conformity, peak-end), Babi on V1: "not even close to being ready to post…
  after you edit, I should be ready to post them."** What was wrong and the rule now:
  - **Repeated lines.** Whisper on a whole line (or the whole preview) MERGES retakes, so "when people thought they were the only
    ones hearing the intercom" said twice read as once. Before calling a cut done, transcribe EVERY spine piece on its own:
    `~/.claude/whisper-venv/bin/python scripts/xml_pieces.py <xml>` (field-producer repo). Any repeat, blank or "Thank you." piece is
    a retake fragment: move that line's in/out past it.
  - **Header pictures: one lane each** (8/9/10). Three icons on one lane at the same time import as ONE picture in Final Cut.
  - **Photos (and captions) split at every cut**, each part connected to its own piece (`attach_span` in fp/story.py). One photo hung
    off one piece and running across cuts left holes in his timeline. `scripts/xml_check.py <xml>` must say gaps none, overlaps none,
    past-piece 0.
  - **About twice the photos: a new one every ~2 s** (21-29 in 38-54 s), from the FIRST word, over the hook too, while the caps header
    + 3 icons stay up for the hook lines (`header.until_line`: last hook line). Photo on the noun; Collins's 3-5 s is too slow for him.
  - The phone preview hid all three problems: check the XML, not the preview.
  - **V2 round 2 (same day): "Shouldn't be seeing gaps like this… too many photos, switching too quickly… make them actually make
    sense in the context of the video, not just the word."** The "gaps" were DEAD AIR inside pieces (flat waveform at clip heads): a
    0.2 s tail of the previous take + up to 2 s of room tone, kept because the tail was "sound" and this bedroom's room tone sits at
    -48..-57 dB. Builder now splits at -42 dB and drops stubs. Run `scripts/xml_deadair.py <xml>`: it must say clean.
  - **Photos: one per IDEA, ~3-3.5 s each (13-17 in 38-53 s)**, chosen for what the sentence is about and held while he's on it
    (a crowd for "in a crowd it stops feeling like your job", a thermometer for "slightly less cold"), not a new photo on every
    noun. ~2 s switching was too fast. Still from the first word, no gaps.
  - **A redo keeps the same file AND project names** (e.g. "Dec 13 Conformity V2") so he can Replace in Final Cut.
  - **His finished MAIN versions (export Dec 13 19:22, `XML/Babi final/Dec 13 Collins MAIN (Babi).fcpxml`), measured against my V2s.
    "You still had too many photos in some of them, and there were still dead silences."**
    - **Cuts:** 1.4-1.9 s shorter per reel. He cut what my -42 dB edges can't hear: a leading filler ("Well," before "this is called
      the illusion", "well" before "and that group"), a doubled phrase at a line head ("so it seems like in these moments" twice,
      Conformity), a 1.35 s false start before "had students" (Bystander), and pauses inside a line down to 0.2-0.27 s (Peak End split
      twice). Outs land ON the last word's decay (still -20..-30 dB), 0.07-0.17 s before my -42 dB out. Rule: read the head of every
      piece's own transcript for fillers/doubles, use `min_pause` 0.25 for Collins reels, never leave a tail past the word.
    - **Photos follow the content, not a count:** 14 in 36 s (Bystander, was 13), 12 in 50 s (Conformity, was 13), 19 in 51 s
      (Transparency, was 16), 14 in 47 s (Peak End, was 17). Fast through the hook's everyday example (group chat 1.3 s → clock 3.0 →
      texting 3.7 → hands 5.3) and long holds on the study (seizure 6 s, Asch lines card 6 s, 3-in-4 card 8 s, whisper 5.8 s).
    - **The hook (his finals, and the reference reel he described): everything pops in one after another, hard cuts, no animation.**
      Caption at 0.00 → icons at 2/4/6 frames (Bystander 5/9/13) → caps header at 8-12 frames (0.27-0.40 s) → first chest photo at
      0.57-0.9 s (Bystander 1.33). Header + icons hold to ~5-6.7 s, past the first or second photo. Positions and sizes: untouched.
    - Songs: Bystander → Loser (Tame Impala instr.) -9 dB; Peak End → In This Shirt 4 -16 dB; the other two kept.
  - **Trial versions of these (Dec 13, `XML/Dec 13 Collins TRIALS.fcpxml`, Bystander + Conformity):** built on HIS MAIN cut (never
    re-cut), all-new photos with about half Gen Z memes he asked for (Waiting Skeleton for "ignored for hours", This Is Fine for "way
    fewer went to help", Spider-Man pointing for "diffusion of responsibility", Kermit tea for "stops feeling like your job", Monkey
    Puppet for "nobody's job"; Drake for "disagree one-on-one / nod along in a group", Is This A Pigeon for "doubt our own eyes",
    Charlie conspiracy board for "secretly working with him", Hide the Pain Harold for "feels worse to disagree", Epic Handshake for
    "one more person… the right answer"). Templates from api.imgflip.com/get_memes, trimmed of their blank text space (Drake's right
    column, white bars). Plus the trial-reels changes: header reworded, captions nudged, a different icon trio, a different song,
    +6-8 frames at the end.

## Updating this skill
Pull first (`git -C ~/.claude/babi-skills pull`). When he exports a finished yap: transcribe it (`fp.transcribe`, medium.en),
1 fps strip, compare to the decision/kit; write the measured lesson here with the reel name and date, update the masterdoc
section (as-filmed ✅), add a changelog line, commit and push.

## Changelog
- 2026-12-13 v0.9: his MAIN export vs my V2s: fillers/doubles at line heads, 0.25 s pauses, outs on the word; photos by content; the staggered hook; meme trials.
- 2026-12-13 v0.8: dead air = stub + room tone (xml_deadair.py), one photo per idea ~3.3 s, same names on redo.
- 2026-12-13 v0.7: Dec 13 psych reels: per-piece retake check, icons on 3 lanes, photos split at cuts, ~2x photos from the first word.
- 2026-12-13 v0.6: Tony Is Coming: Collins captions are his default caption look; check unclear words on the raw clip.
- 2026-12-11 v0.1: from the five Dec 9 yap reels (his finals vs drafts and my Round 2), the masterdoc update, and the first four kits.
- 2026-12-12 v0.2: car talking heads (Dec 12): photo squares with pops, one gag word, any song folder.
- 2026-12-12 v0.3: his car-reel re-edit: photos above the head, captions at one fixed height, tighter line heads, his song swaps.
- 2026-12-12 v0.5: Babi's Collins re-edit: tight_edges at −42 dB, no breaths, bigger icons, header lower.
- 2026-12-12 v0.4: Collins format (caps concept header + icons, small lowercase captions, back-to-back chest photos, piano bed).
