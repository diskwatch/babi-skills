#!/usr/bin/env python3
"""Find which song plays under a reel, even far below speech.

  songmatch.py index  <folder or file>...            save songs once (re-run = only new files)
  songmatch.py match  <reel>... [--json out.json] [--in <path part>] [--quick]
  songmatch.py preview "<artist title>"... --reel <reel>...   screen Apple's free 30 s previews
              [--n 25] = songs per search, [--terms-file list.txt] = one search per line
  songmatch.py speed <reel> --in <song>              find a slowed or sped-up version
  songmatch.py pieces <reel> --in <song>             show the match every 5 s, to settle a CHECK
  songmatch.py selftest                              hide a known song under noise and find it

How: both sounds are spectrally whitened (loud speech stops dominating), then cross-correlated.
The peak is reported in sigmas. Unrelated songs top out near 6-7.
  CONFIRMED  >= 14, or >= 9 with two parts of the reel agreeing on the song time
  CHECK      anything else >= 7.5: run `pieces`, it is NOT proof        otherwise no match
"""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile, time, urllib.parse
import numpy as np
from scipy.fft import rfft, irfft, next_fast_len
from scipy.signal import stft, istft

SR = 4000            # 60-1900 Hz is enough for music, and half the work of 8 kHz
WIN = 12 * SR        # query window: longer = more sensitive, but a cut in the music breaks it
N = 1 << 18          # FFT block
STEP = N - WIN
WORKERS = 3          # leave cores for Babi's renders
HIT, PAIR, MAYBE = 14.0, 9.0, 7.5
CACHE = os.path.expanduser("~/.cache/babi-find-song")
SFX = re.compile(r"sound ?(effect|fx)|\bsfx\b|whoosh|shutter|freesound|DJI_|risers?\b", re.I)
AUDIO = (".mp3", ".m4a", ".wav", ".aif", ".aiff", ".flac", ".mp4", ".webm", ".opus", ".mov", ".m4v")

def load(path, limit=900):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-t", str(limit), "-i", path, "-vn",
                        "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)

def white(x):
    if len(x) < 2048: return np.zeros(0, np.float32)
    f, _, Z = stft(x, SR, nperseg=512, noverlap=384)
    Z = Z / (np.abs(Z) + 1e-4); Z[(f < 60) | (f > 1900)] = 0
    return istft(Z, SR, nperseg=512, noverlap=384)[1].astype(np.float32)

def walk(paths):
    for p in paths:
        if os.path.isfile(p): yield p; continue
        for d, _, fs in os.walk(p):
            for f in sorted(fs):
                if f.lower().endswith(AUDIO) and not f.startswith("._"): yield os.path.join(d, f)

def read_index():
    try: return json.load(open(CACHE + "/index.json"))
    except FileNotFoundError: return {}

def index(paths):
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(CACHE, exist_ok=True); idx = read_index(); t0 = time.time()
    todo = []
    for p in walk(paths):
        p = os.path.abspath(p); s = os.stat(p); sig = f"{s.st_size}-{int(s.st_mtime)}"
        if idx.get(p, {}).get("sig") != sig: todo.append((p, sig))
    def one(a):
        p, sig = a; x = load(p)
        if len(x) < 20 * SR or SFX.search(os.path.basename(p)): return p, {"sig": sig, "key": None}      # sound effect, not a song
        k = hashlib.md5((p + sig).encode()).hexdigest()[:16]
        np.save(f"{CACHE}/{k}.npy", white(x).astype(np.float16)); return p, {"sig": sig, "key": k}
    with ThreadPoolExecutor(WORKERS) as ex:
        for p, v in ex.map(one, todo): idx[p] = v
    json.dump(idx, open(CACHE + "/index.json", "w"), ensure_ascii=False)
    print(f"{len(todo)} new, {sum(bool(v['key']) for v in idx.values())} songs indexed, {time.time()-t0:.0f}s")

def queries(path, speeds, quick=False):
    """Up to 3 windows spread over the reel (quick: only the middle one), optionally at other playback speeds."""
    x = load(path, 180); out = []
    for sp in speeds:
        y = x if sp == 1 else np.interp(np.arange(0, len(x) - 1, 1 / sp), np.arange(len(x)), x).astype(np.float32)
        w = white(y); L = min(WIN, len(w))
        if L < 5 * SR: continue
        starts = sorted({0, max(0, (len(w) - L) // 2), max(0, len(w) - L)})
        if quick: starts = starts[len(starts) // 2:][:1]
        out += [(sp, s / SR, w[s:s + L]) for s in starts]
    return out

def correlate(Q, songs):
    """Q: list of (id, t0, seg). songs: iterable of (name, white). Returns {id: [(z, name, offset at reel start, cuts, two windows agree)]}.
    The offset comes from the EARLIEST window that hits, because editors cut the music mid-reel."""
    ids = [q[0] for q in Q]
    F = np.stack([np.conj(rfft(q[2] / (np.linalg.norm(q[2]) + 1e-9), N)) for q in Q]).astype(np.complex64)
    best = {i: {} for i in set(ids)}
    for name, s in songs:
        s = np.nan_to_num(s.astype(np.float32))
        # local loudness, so files with silent gaps (sound effect packs) don't fake a peak
        e = np.concatenate([[0], np.cumsum(s.astype(np.float64) ** 2)]); g = s.std()
        lo = np.arange(len(s)); hi = np.minimum(lo + WIN, len(s))
        sd = np.sqrt(np.maximum((e[hi] - e[lo]) / WIN, (g * .5) ** 2)) + 1e-9
        for b in range(0, max(1, len(s) - SR * 4), STEP):
            S = rfft(s[b:b + N], N)
            c = np.abs(irfft(F * S, N, axis=1, workers=WORKERS)[:, :STEP])     # unit query => sigma units
            m = min(STEP, len(s) - b); c = c[:, :m] / sd[b:b + m]
            k = c.argmax(1); z = c[np.arange(len(k)), k]
            for i, (q, zz, kk) in enumerate(zip(Q, z, k)):
                w = best[q[0]].setdefault(name, {})
                if zz > w.get(q[1], (0,))[0]: w[q[1]] = (float(zz), (b + int(kk)) / SR - q[1])
    def pick(w):
        hits = [w[t] for t in sorted(w) if w[t][0] >= MAYBE] or [max(w.values())]
        return max(v[0] for v in w.values()), hits[0][1], any(abs(h[1] - hits[0][1]) > .1 for h in hits), \
            any(abs(a[1] - b[1]) < .06 for i, a in enumerate(hits) for b in hits[:i])
    return {i: sorted(((*pick(w)[:1], n, *pick(w)[1:]) for n, w in d.items()), reverse=True) for i, d in best.items()}

def verdict(z, agree=False): return "CONFIRMED" if z >= HIT or (z >= PAIR and agree) else "CHECK" if z >= MAYBE else "no match"

def match(reels, out=None, only=None, speeds=(1,), quick=False):
    idx = {p: v["key"] for p, v in read_index().items() if v["key"] and os.path.exists(p) and (not only or only in p)}
    if not idx: sys.exit("No indexed songs. Run: songmatch.py index <folder>")
    songs = lambda: ((p, np.load(f"{CACHE}/{k}.npy")) for p, k in idx.items())
    t0 = time.time(); res = {}; B = 12
    for a in range(0, len(reels), B):                     # batch reels so each song is read once per batch
        Q = [((r, sp), t, w) for r in reels[a:a + B] for sp, t, w in queries(r, speeds, quick)]
        if not Q: continue
        for (r, sp), L in correlate(Q, songs()).items():
            res.setdefault(r, []).extend((z, n, o, sp, cut, ag) for z, n, o, cut, ag in L[:4])
        for r in reels[a:a + B]:
            L = res[r] = sorted(res.get(r, []), reverse=True)[:4]
            z, n, o, sp, cut, ag = L[0] if L else (0, "too short or silent", 0, 1, False, False)
            extra = f"  song time at reel start {o:.2f}s" + (f"  speed x{sp}" if sp != 1 else "") + ("  (music is cut or loops later in the reel)" if cut else "") if z >= MAYBE else ""
            print(f"{verdict(z, ag):9} {z:5.1f}  {os.path.basename(r)}  ->  {os.path.basename(n)}{extra}", flush=True)
        if out: json.dump(res, open(out, "w"), ensure_ascii=False, indent=0)
    print(f"{len(reels)} reels x {len(idx)} songs in {time.time()-t0:.0f}s")
    return res

def speed(reel, only):
    """Named song, no match: the reel may play it slowed or sped up. Sweeps 0.75x to 1.3x (about 40 s per song)."""
    x = load(reel, 180); t0 = max(0, len(x) / SR / 2 - 5); seg = x[int(t0 * SR):int((t0 + 9) * SR)]
    for p, v in read_index().items():
        if not v["key"] or only not in p: continue
        s = [("s", np.load(f"{CACHE}/{v['key']}.npy"))]; best = (0, 1, 0); V = np.arange(.75, 1.3, .0005)
        for a in range(0, len(V), 24):                      # the match is lost if the speed is off by about 0.05%
            Q = [((r,), 0, white(np.interp(np.arange(0, len(seg) - 1, 1 / r), np.arange(len(seg)), seg).astype(np.float32))[:WIN]) for r in V[a:a + 24]]
            for (r,), L in correlate(Q, s).items(): best = max(best, (L[0][0], float(r), L[0][2]))
        z, r, o = best
        print(f"{verdict(z):9} {z:5.1f}  {os.path.basename(p)}  at {r * 100:.1f}% speed, song time at reel start {o - t0 * r:.1f}s", flush=True)

def pieces(reel, only):
    """A real match keeps one song time (or jumps by whole loops). A false one points at the same spot in the song each time."""
    w = white(load(reel, 180)); L = 9 * SR
    for p, v in read_index().items():
        if not v["key"] or only not in p: continue
        print(os.path.basename(p)); s = [("s", np.load(f"{CACHE}/{v['key']}.npy"))]
        Q = [(t, 0, w[t * SR:t * SR + L]) for t in range(0, max(1, (len(w) - L) // SR + 1), 5)]
        for t, R in correlate(Q, s).items(): print(f"  reel {t:3}s  score {R[0][0]:5.1f}  song {R[0][2]:7.2f}s  song minus reel {R[0][2] - t:7.2f}s")

def preview(terms, reels, n=5):
    """Apple's public search API gives official 30 s previews: no login, no bot check."""
    from concurrent.futures import ThreadPoolExecutor
    curl = lambda u: subprocess.run(["curl", "-sfL", "-m", "25", u], capture_output=True).stdout
    Q = [((r, 1), t, w) for r in reels for _, t, w in queries(r, (1,))]; top = {}; seen = set()
    with tempfile.TemporaryDirectory() as d:
        def fetch(r):
            f = f"{d}/{r['trackId']}.m4a"; open(f, "wb").write(curl(r["previewUrl"])); w = white(load(f)); os.remove(f)
            return f"{r['artistName']} - {r['trackName']}", w
        for term in terms:
            t0 = time.time()
            try: R = json.loads(curl("https://itunes.apple.com/search?" + urllib.parse.urlencode(
                    dict(term=term, media="music", entity="song", limit=n))))["results"]
            except ValueError: print("search failed:", term, flush=True); time.sleep(5); continue
            R = [r for r in R if r.get("previewUrl") and r["trackId"] not in seen]; seen |= {r["trackId"] for r in R}
            with ThreadPoolExecutor(4) as ex: S = [s for s in ex.map(fetch, R) if len(s[1]) > 5 * SR]
            S = [(f"{name} #{i}", w) for i, (name, w) in enumerate(S)]
            for (reel, _), L in correlate(Q, S).items():
                top[reel] = sorted(top.get(reel, []) + [x[:2] for x in L[:3]], reverse=True)[:3]
                if L and L[0][0] >= HIT: print("HIT", f"{L[0][0]:.1f}", os.path.basename(reel), "->", L[0][1], flush=True)
            time.sleep(max(0, 3 - time.time() + t0))         # Apple allows about 20 searches a minute
    print(len(seen), "previews checked")
    top = {r: L for r, L in top.items() if L}
    for r, L in top.items(): print(f"{verdict(L[0][0]):9} {L[0][0]:5.1f}  {os.path.basename(r)}  ->  {L[0][1]}")
    print("A preview is only 30 s of the song: 'no match' here does not rule the song out.")

def selftest():
    idx = [(p, v["key"]) for p, v in read_index().items() if v["key"]][:25]
    if not idx: sys.exit("index some songs first")
    p = idx[len(idx) // 2][0]; m = load(p)[40 * SR:75 * SR]; speech = load(idx[0][0])[30 * SR:30 * SR + len(m)]
    for db in (12, 18, 24):                                  # another song stands in for the voice
        x = speech[:len(m)] / speech.std() + m[:len(speech)] / m.std() * 10 ** (-db / 20)
        w = white(x); Q = [("t", s / SR, w[s:s + WIN]) for s in (0, len(w) - WIN)]
        L = correlate(Q, ((q, np.load(f"{CACHE}/{k}.npy")) for q, k in idx[1:]))["t"][0]
        print(f"{db} dB under: {'PASS' if L[1] == p and abs(L[2] - 40) < .1 else 'FAIL'} {L[0]:.1f} at {L[2]:.2f}s")

if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("cmd", choices=["index", "match", "preview", "speed", "pieces", "selftest"]); a.add_argument("args", nargs="*")
    a.add_argument("--json"); a.add_argument("--in", dest="only"); a.add_argument("--quick", action="store_true")
    a.add_argument("--reel", nargs="+", default=[]); a.add_argument("--n", type=int, default=5)
    a.add_argument("--terms-file"); o = a.parse_intermixed_args()
    if o.cmd == "index": index(o.args)
    elif o.cmd == "match": match(o.args, o.json, o.only, (1,), o.quick)
    elif o.cmd == "pieces": pieces(o.args[0], o.only or sys.exit("add --in <part of the song's path>"))
    elif o.cmd == "speed": speed(o.args[0], o.only or sys.exit("add --in <part of the song's path>"))
    elif o.cmd == "preview": preview(o.args + ([l.strip() for l in open(o.terms_file) if l.strip()] if o.terms_file else []), o.reel, o.n)
    else: selftest()
