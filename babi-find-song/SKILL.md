---
name: babi-find-song
description: Use when Babi wants to know what song is in a reel, Short or video ("what's the song", "find these songs", a list of Instagram links), when Instagram only says "Original audio", when a reference reel's music has to be copied into an edit, when a song guess needs proof, or when counting which songs from the library an account uses most.
---

# Find the song in a reel

Two tools, two jobs. `recognize.py` **names** an unknown song (it removes the voice, then asks Shazam's service). `songmatch.py` **proves** a name by lining up the sound waves, and gives the start time. A name without proof is a guess.

```bash
S=~/.claude/skills/babi-find-song/scripts
M="$HOME/.claude/whisper-venv/bin/python $S/songmatch.py"     # in zsh call it as ${=M}
R="$HOME/.claude/song-venv/bin/python $S/recognize.py"        # in zsh call it as ${=R}
```

## Steps

1. **Read the label.** Open each reel in Chrome and read `a[href*="/reels/audio/"]`. "Artist • Song" is the answer. "Original audio" means keep going (yt-dlp's `track` is empty for Instagram, and the audio page adds nothing).
2. **Get the audio** into the scratchpad: `yt-dlp -f "ba/b" -o "%(id)s.%(ext)s" <links>`.
3. **Check Babi's library**, all reels in one call. This is free and has no limits, so do it before step 4.
   ```bash
   ${=M} index "/Volumes/4TBSSD_4/Babi NR Content/Songs"      # reads only new files
   ${=M} match *.m4a --json found.json
   ```
4. **Name the rest**, in the background, one run at a time:
   ```bash
   ${=R} <work folder> <unmatched reels>
   ```
   The service takes about 4 or 5 requests, then refuses for several minutes. The script waits by itself, so 11 reels took about 17 minutes. Reels that come back blank: run again with `PIECES=12` in front.
5. **Get the full song and prove it.** One download at a time.
   ```bash
   yt-dlp -x --audio-format mp3 --audio-quality 0 --match-filter "duration<600" -o "songs/Artist - Title.%(ext)s" "ytsearch1:Artist Title"
   ${=M} index songs; ${=M} match <work folder>/htdemucs/<reel>/no_vocals.wav --in songs/
   ```
   Match the `no_vocals.wav` version: removing the voice raised one score from 8.2 to 10.2 and another from 28 to 40. If YouTube refuses, prove it with Apple's free 30 s clips: `${=M} preview "Artist Title" --n 10 --reel <reel>`.
6. **Named but no match?** It's usually another version. Run `${=M} speed <no_vocals.wav> --in "Song Title"` (about 40 s) to catch slowed or sped-up edits. Then look for official slowed versions, remixes and same-title songs by other artists (compare lengths on iTunes).

If the recognizer stays blocked, use the creator's usual songs as guesses: `python3 $S/yt_credits.py @handle 100`, then `preview --terms-file list.txt --n 40`. Last resort: give Babi the links to Shazam on their phone.

## Reading the score

| Verdict | Means |
|---|---|
| CONFIRMED | 14 or more, or 9 or more with two parts of the reel agreeing. It's the song |
| CHECK | Not proof, even at 10. Run `${=M} pieces <no_vocals.wav> --in "Title"` |
| no match | Not this recording. Unrelated songs usually score 5 to 7 |

- **Settling a CHECK with `pieces`:** "song minus reel" stays the same = real. It jumps by whole loops (2.00 s, 4.00 s...) = real, a looped beat, so pick the start by ear. "Song" stays at one spot while the reel moves on = false (a fading song ending scored 10.8 this way).
- "Song time at reel start" is where to start the song in the edit. If it says the music is cut or loops, later parts need their own offset. Trust it over the recognizer's time, because looped songs repeat.
- "No match" on a preview covers only those 30 seconds. On the full song it still misses remixes, covers and other speeds (use `speed`).

## Report

One row per reel: link, song and artist, start time, proof (label or score), file path. List unproven names and blanks separately, with links.

## Most used songs on an account

Pull the audio of the posted reels (3 at a time), run `match posted/*.* --quick --in "Babi NR Content/Songs" --json posted.json`, and count only CONFIRMED ones. `--quick` checks one 12 s window; run the leftovers without it.

## Don't repeat these

| Tried | Result |
|---|---|
| Spectral-peak fingerprints | Lost the song about 18 dB under a voice, so its "no match" was wrong |
| 6 s windows at 8 kHz, song by song | Right answers, but over 20 minutes instead of 90 s |
| Many recognizer requests at once | Blocked for several minutes. Never try to get around the limit |
| ShazamKit from the command line | Refused by Apple (error 202) |
| YouTube's "not a bot" check | Never bypass it. Wait, or use `preview` |
| Several scans at once | Mac load over 200, everything slowed down |

## Setup on a new Mac
`uv venv -p 3.12 ~/.claude/song-venv && uv pip install -p ~/.claude/song-venv/bin/python shazamio demucs soundfile`. `songmatch.py` needs numpy and scipy (already in `whisper-venv`). Both need ffmpeg and yt-dlp.
