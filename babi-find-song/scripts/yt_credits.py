#!/usr/bin/env python3
"""Songs YouTube credits on a creator's recent Shorts = the best guess list for their uncredited reels.
  yt_credits.py <channel url or @handle> [how many, default 60]"""
import json, re, subprocess, sys, time
ch = sys.argv[1]; n = sys.argv[2] if len(sys.argv) > 2 else "60"
ch = ch if ch.startswith("http") else "https://www.youtube.com/" + ch
ids = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", n, "--print", "%(id)s\t%(title)s", ch.rstrip("/") + "/shorts"],
                     capture_output=True, text=True).stdout.splitlines()
fail = 0; songs = {}
for l in ids:
    i, title = l.split("\t", 1)
    h = subprocess.run(["curl", "-s", "-m", "20", "-A", "Mozilla/5.0", "-H", "Accept-Language: en-US",
                        "https://www.youtube.com/watch?v=" + i], capture_output=True).stdout.decode("utf8", "ignore")
    if len(h) < 100000: fail += 1
    for m in re.finditer(r'"videoAttributeViewModel":\{', h):
        s = h[m.start():m.start() + 3000]
        g = [re.search(p, s) for p in (r'"title":("(?:[^"\\]|\\.)*")', r'"subtitle":("(?:[^"\\]|\\.)*")', r'"secondarySubtitle":\{"content":')]
        if all(g):                                   # no album line = a person or topic card, not a song
            songs.setdefault(f"{json.loads(g[1][1])} {json.loads(g[0][1])}", []).append(title)
    time.sleep(.7)
for s, t in songs.items(): print(s, "\t<-", "; ".join(t)[:120])
print(f"{len(ids)} Shorts, {len(songs)} songs, {fail} pages would not load", file=sys.stderr)
