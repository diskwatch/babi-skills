#!/usr/bin/env python3
"""Pre-built yap reel kits: script + header + visuals + song decided BEFORE Babi films, so his talking head
becomes a finished Final Cut project with one command and little thinking.

  yap_kit.py placeholder <kit.json> <event_dir>        robot-voice "take" (macOS say + a still of his set) into <event_dir>/_Drop
  yap_kit.py decide <kit.json> <shoot> [clip ...]       match every script line to the LAST clean take in the shoot's
                                                        transcripts, attach the kit's visuals to their anchor words, write
                                                        <event>/_pipeline/decisions/<kit id>.json (then: python -m fp build)

Kit JSON (kits/*.json in this skill):
{"id", "project", "title", "header", "header_until": 7, "caption",
 "song": {"file": abs path, "in": s, "match": [ref song, ref in, ref dB]},   # gain set so it is as loud as the ref at its dB
 "yellow": [...], "lines": ["script line", ...],
 "overlays": [{"line_has": "words in the line", "word": "anchor", "kind": "pop", "file": abs png/jpg, "w": 600, "hold": 2.2},
              {"line_has": "...", "word": "anchor", "kind": "broll", "clip": abs path, "src": s, "dur": 2.5}]}
Lines are matched by words, so retakes, small rewordings and his reordering all work; unmatched lines are printed.
"""
import difflib, json, re, subprocess, sys
from pathlib import Path

FP = Path.home() / "Code/Claude Projects/field-producer"
PY = Path.home() / ".claude/whisper-venv/bin/python"
STILL_SRC = "/Volumes/Babi's 2TB/Babiontherun/Fall26/Fall26 20261018_1446_EDT.fcpbundle/Dec 9 Yap Reels/Original Media/IMG_3632.mov"


def norm(t):
    return re.sub(r"[^a-z0-9' ]", " ", t.lower().replace("’", "'")).split()


def placeholder(kit, event_dir):
    k = json.load(open(kit))
    ev = Path(event_dir); drop = ev / "_Drop"; drop.mkdir(parents=True, exist_ok=True)
    work = ev / "_pipeline" / "kits"; work.mkdir(parents=True, exist_ok=True)
    text = " ".join(k["lines"]).replace("“", "").replace("”", "")
    aiff = work / f"{k['id']}.aiff"
    subprocess.run(["say", "-v", "Eddy (English (US))", "-r", "170", "-o", str(aiff), text], check=True)
    still = work / "still.png"
    if not still.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "40", "-i", STILL_SRC, "-frames:v", "1", "-vf",
                        "scale=1080:1920,drawbox=x=0:y=1800:w=1080:h=70:color=black@0.45:t=fill", str(still)], check=True)
        from PIL import Image, ImageDraw, ImageFont
        im = Image.open(still); d = ImageDraw.Draw(im)
        d.text((540, 1835), "PLACEHOLDER VOICE: swap in Babi's take", fill="white", anchor="mm",
               font=ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 34, index=1))
        im.save(still)
    out = drop / f"KIT {k['id']}.mov"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", str(still), "-i", str(aiff),
                    "-af", "apad=pad_dur=0.6", "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-ar", "48000", "-shortest", str(out)], check=True)
    print(out)


def rms_db(path, start, dur=60):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", path, "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    return 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-12)


def song_db(song):
    if "db" in song:
        return song["db"]
    ref, ref_in, ref_db = song["match"]
    return round(float(ref_db + rms_db(ref, ref_in) - rms_db(song["file"], song.get("in", 0))), 1)


def best_takes(lines, words_by_clip):
    """For every script line, the LAST window of spoken words (any clip, recording order) that matches it >= 0.72."""
    picks = []
    for li, line in enumerate(lines):
        target = norm(line); n = len(target); cands = []
        for clip in sorted(words_by_clip):
            ws = words_by_clip[clip]; toks = [w[2] for w in ws]
            for i in range(len(ws)):
                if difflib.SequenceMatcher(None, toks[i:i + 3], target[:3]).ratio() < 0.6:
                    continue
                top = None
                for m in range(max(2, n - 3), n + 4):
                    win = toks[i:i + m]
                    if len(win) < m:
                        break
                    r = difflib.SequenceMatcher(None, win, target).ratio()
                    if top is None or r > top["r"]:
                        top = dict(clip=clip, i=i, m=m, r=r, **{"in": ws[i][0], "out": ws[i + m - 1][1]})
                if top and top["r"] >= 0.72:
                    cands.append(top)
        best = None
        if cands:
            cands.sort(key=lambda c: (c["clip"], c["in"]))
            takes = []                                   # windows starting within 2.5 s of each other = one take
            for c in cands:
                if takes and takes[-1][0]["clip"] == c["clip"] and c["in"] - takes[-1][0]["in"] < 2.5:
                    takes[-1].append(c)
                else:
                    takes.append([c])
            takes = [max(t, key=lambda c: c["r"]) for t in takes]
            rmax = max(c["r"] for c in takes)
            best = [c for c in takes if c["r"] >= rmax - 0.08][-1]     # last complete take (babi-simple-reels rule)
        picks.append(best)
        print(f"L{li + 1:02d} {'%.2f' % best['r'] if best else 'MISSING':7} "
              f"{(best['clip'] + ' %.2f-%.2f' % (best['in'], best['out'])) if best else ''}  {line[:70]}")
    return picks


def decide(kit, shoot, clips):
    k = json.load(open(kit))
    sys.path.insert(0, str(FP))
    from fp.config import load_shoot
    cfg = load_shoot(shoot)
    tdir = cfg["pipe_dir"] / "transcripts"
    st = json.load(open(cfg["pipe_dir"] / "state.json"))
    files = st.get("files", st)
    clips = clips or sorted(n for n, r in files.items() if isinstance(r, dict) and r.get("kind") in ("takes", "clip"))
    wbc = {}
    for c in clips:
        segs = json.load(open(tdir / (c.rsplit(".", 1)[0] + ".json")))
        wbc[c] = [(w[0], w[1], (norm(w[2]) or [""])[0]) for s in segs for w in s.get("w", [])]
    picks = best_takes(k["lines"], wbc)
    out_lines = []
    for li, (line, p) in enumerate(zip(k["lines"], picks)):
        if not p:
            continue
        L = {"clip": p["clip"], "in": round(p["in"], 2), "out": round(p["out"], 2), "text": line}
        ws = wbc[p["clip"]][p["i"]:p["i"] + p["m"]]
        for ov in k["overlays"]:
            if not set(norm(ov["line_has"])) <= set(norm(line)):
                continue
            hit = next((w for w in ws if w[2].startswith(norm(ov["word"])[0])), None)
            if ov["kind"] == "pop":
                L.setdefault("pops", []).append({"file": ov["file"], "word": ov["word"], "w": ov.get("w", 600), "y": ov.get("y", 1280),
                                                 "hold": ov.get("hold", 2.0), "db": -16})
            else:
                at = max(0.0, (hit[0] if hit else p["in"]) - p["in"])
                L.setdefault("broll", []).append({"at": round(at, 2), "clip": ov["clip"], "src": ov.get("src", 1.0)})
                L["broll_end"] = round(min(at + ov.get("dur", 2.5), p["out"] - p["in"]), 2)
        out_lines.append(L)
    song = dict(k["song"]); song["db"] = song_db(song); song.pop("match", None)
    dec = {"kind": "takes", "vertical": True, "skill": "babi-yap-reels", "captions": True, "caption_style": "karaoke",
           "yellow": k.get("yellow", []), "min_pause": 0.5, "dialogue_db": 0, "output_id": k["id"], "title": k["title"],
           "project": k["project"], "header": {"text": k["header"], "until": k.get("header_until", 7)},
           "caption": k.get("caption"), "note": f"yap kit {k['id']}: lines matched to the last clean take", "song": song,
           "lines": out_lines}
    dd = cfg["pipe_dir"] / "decisions"; dd.mkdir(parents=True, exist_ok=True)
    out = dd / f"{k['id']}.json"
    json.dump(dec, open(out, "w"), indent=1)
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "placeholder":
        placeholder(sys.argv[2], sys.argv[3])
    elif cmd == "decide":
        decide(sys.argv[2], sys.argv[3], sys.argv[4:])
