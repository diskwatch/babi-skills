#!/usr/bin/env python3
"""Name an unknown song: strip the voice, then ask the Shazam service about 12 s pieces, slowly.
  ~/.claude/song-venv/bin/python recognize.py <work folder> <reel>...
Pauses 6 minutes whenever the service says 'too many requests'. Re-running continues where it stopped.
PIECES=12 before the command tries more pieces of reels that came back blank.
A result is a NAME TO PROVE with songmatch.py, not proof."""
import asyncio, collections, json, os, subprocess, sys, uuid, warnings
warnings.filterwarnings("ignore")
import aiohttp, numpy as np, soundfile as sf
from shazamio import Shazam
from shazamio.converter import Converter
from shazamio.misc import ShazamUrl
from shazamio_core import Recognizer

GAP, WAIT, PIECES = 15, 360, int(os.environ.get("PIECES", 5))   # seconds between requests, pause after a refusal, tries per reel. Faster gets the Mac blocked
work, reels = os.path.abspath(sys.argv[1]), sys.argv[2:]
os.makedirs(work, exist_ok=True); state = work + "/recognized.json"
done = json.load(open(state)) if os.path.exists(state) else {}
rid = lambda p: os.path.splitext(os.path.basename(p))[0]
stem = lambda i: f"{work}/htdemucs/{i}/no_vocals.wav"

todo = []
for p in reels:
    i = rid(p)
    if not os.path.exists(stem(i)):
        w = f"{work}/{i}.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", p, "-vn", "-ac", "2", "-ar", "44100", w], check=True); todo.append(w)
if todo:
    r = subprocess.run([sys.executable, "-m", "demucs", "-d", "mps", "--two-stems", "vocals", "-n", "htdemucs", "-o", work, *todo], capture_output=True, text=True)
    if r.returncode: sys.exit("voice removal failed: " + r.stderr[-400:])
    for w in todo: os.remove(w)
    print(f"voice removed from {len(todo)} reels", flush=True)

async def ask(http, piece):
    g = await Recognizer().recognize_path(piece)
    d = Converter.data_search("America/Toronto", g.signature.uri, g.signature.samples, g.timestamp)
    u = ShazamUrl.SEARCH_FROM_FILE.format(language="en-US", device="iphone", endpoint_country="US",
                                          uuid_1=str(uuid.uuid4()).upper(), uuid_2=str(uuid.uuid4()).upper())
    async with http.post(u, json=d, headers=Shazam().headers()) as r:
        return r.status, (await r.json(content_type=None) if r.status == 200 else None)

def plan():
    """One piece per reel per round (loudest music first), so one hard reel can't use up all the requests."""
    P = {}
    for p in reels:
        x, sr = sf.read(stem(rid(p))); x = x.mean(1); T = len(x) / sr
        loud = lambda t: float(np.sqrt((x[int(t * sr):int((t + 12) * sr)] ** 2).mean()))
        P[rid(p)] = sorted(range(0, max(1, int(T - 12)), 6), key=loud, reverse=True)[:PIECES]
    return [(i, ts[n]) for n in range(PIECES) for i, ts in P.items() if n < len(ts)]

async def main():
    waits = 0
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as http:
        queue = plan()
        while queue:
            i, t = queue[0]; d = done.setdefault(i, {"asked": [], "hits": []})
            if d["hits"] or t in d["asked"]: queue.pop(0); continue
            x, sr = sf.read(stem(i)); y = x.mean(1)[int(t * sr):int((t + 12) * sr)]; f = f"{work}/piece.wav"
            sf.write(f, y / (abs(y).max() + 1e-9) * .9, sr)
            try: st, j = await ask(http, f)
            except Exception as e: st, j = type(e).__name__, None
            if st != 200:
                waits += 1
                if waits > 12: sys.exit(f"Still refused ({st}). Run the same command again later.")
                print(f"service answered {st}, waiting {WAIT // 60} min", flush=True); await asyncio.sleep(WAIT); continue
            queue.pop(0); d["asked"].append(t); k = j.get("track")
            if k:
                m = j["matches"][0]
                d["hits"].append({"song": f"{k['subtitle']} - {k['title']}", "piece": t, "song_time": m.get("offset"), "timeskew": m.get("timeskew")})
                print(i, "->", d["hits"][-1]["song"], f"(reel {t}s = song {m.get('offset')}s)", flush=True)
            json.dump(done, open(state, "w"), indent=1, ensure_ascii=False)
            await asyncio.sleep(GAP)
    print("not recognized:", ", ".join(rid(p) for p in reels if not done[rid(p)]["hits"]) or "none")
asyncio.run(main())
