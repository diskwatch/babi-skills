"""Grad Year Songs V2 + 2 shorts (Dec 15 2026), from Babi's re-cut of V1 (his export: ~/Downloads/Grad Year Songs V1.fcpxmld).
His rules, carried through every person:
  - no name call before the question where it can go ("when did you graduate high school?" alone); filler like "hold on, what year is it?" goes
  - the song starts the instant the answer ends, and the picture FREEZES right away (no live footage under the song)
  - the hook starts ~0.1 s before the sung onset of the hook word itself (skip pickups), ~1.7-2.2 s, ending on a beat
  - the card never covers a face: Vision face boxes on the freeze frame, card goes beside the face
People 1-5 use his exact numbers. python3 build_v2.py [--preview]"""
import subprocess, json, os, sys
import numpy as np
from fractions import Fraction as F
from urllib.parse import quote
from html import escape as E
import make_cards as MC
D = os.path.dirname(os.path.abspath(__file__))
FACEDET = "/private/tmp/claude-501/s/241760505376/scratchpad/facedet"   # swiftc -O faces.swift (Vision face rectangles)
TB = 30
def q(x): return F(round(F(x) * TB), TB)
def r(f):
    f = F(f); return f"{f.numerator}/{f.denominator}s" if f.denominator != 1 else f"{f.numerator}s"
SONGS = {l.split("\t")[0]: l.rstrip("\n").split("\t")[1:] for l in open(f"{D}/Songs/songs.tsv")}
MV = {k: v[1] for k, v in json.load(open(f"{D}/Songs/hooks.json")).items()}
GAIN = {k: min(v, 6) for k, v in json.load(open(f"{D}/Songs/gain.json")).items()}

def rms(c):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/Clips/{c}.MOV", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same"))[::160] + 1e-9)
RMS = {}
def R(c): return RMS.setdefault(c, rms(c))
def onset(c, t, back=0.25, thr=-42):
    x = R(c)
    for i in range(max(int((t - back) * 100), 4), int((t + 0.3) * 100)):
        if x[i] > thr and (x[i - 4:i] < thr).all(): return max(i / 100 - 0.05, 0)
    return max(t - 0.06, 0)
def decay(c, t, thr=-42):
    x = R(c); i = int(t * 100) + 10
    while i < len(x) - 15 and not (x[i:i + 15] < thr).all(): i += 1
    return min(i / 100 + 0.04, len(x) / 100)
_dur = {}
def probe(p):
    if p not in _dur:
        _dur[p] = F(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()).limit_denominator(6000)
    return _dur[p]

# ---- people ---------------------------------------------------------------------------------------------
# talk: list of exact (in, out) source pieces, or a word spec ("q", q_start_word, q_end_word, ans_word[, ans_end_word])
# hold: freeze value (None = answer end + 0.2) ; hook: (song start, song length) ; card: None = auto from faces, or (x, y) top-left px
BABI_EXACT = {   # Babi's own V1 re-cut, copied frame for frame
 "Rick":   dict(talk=[(F(1324, 30), F(1324, 30) + F(41, 30)), (F(694, 15), F(694, 15) + F(2, 3))], hold=F(1398, 30), hook=(F(4132530, 720000), F(50, 30)),
                card=(130 + round(23.1771 * 19.2), 1060 - round(27.8372 * 19.2))),
 "Allie":  dict(talk=[(F(13, 2), F(13, 2) + F(47, 30)), (F(372, 30), F(372, 30) + F(31, 30))], hold=F(408, 30), hook=(F(30248786, 720000), F(50, 30)), card=(520, 270)),
 "Andrew": dict(talk=[(F(133, 30), F(133, 30) + F(67, 30))], hold=F(7), hook=(F(40058485, 720000), F(56, 30)), card=(130, 1060)),
 "Marcus": dict(talk=[(F(18, 30), F(18, 30) + F(97, 30))], hold=F(122, 30), hook=(F(191, 3), F(61, 30)), card=(130, 270)),
 "Bex":    dict(talk=[(F(17, 15), F(17, 15) + F(33, 10))], hold=F(5), hook=(F(34783957, 720000), F(11, 5)), card=(130, 1060)),
}
SNAP = json.load(open("/private/tmp/claude-501/s/241760505376/scratchpad/snap.json"))   # onset-snapped hook starts + beat lengths
PEOPLE = {
 "Rick":     ("IMG_3959", None, "2005"),
 "Allie":    ("IMG_3967", None, "2014a"),
 "Andrew":   ("IMG_3960", None, "2003"),
 "Marcus":   ("IMG_3962", None, "2020"),
 "Bex":      ("IMG_3967", None, "1999"),
 "Jake":     ("IMG_3969", ("q", 1.58, 2.44, 4.45), "2014b"),
 "Babi":     ("IMG_3971", "babi", "2022"),
 "Adam":     ("IMG_3959", ("q", 2.14, 3.12, 4.82, 5.9), "2004"),
 "Jess":     ("IMG_3967", ("q", 17.60, 18.54, 20.28), "2012"),
 "Rashid":   ("IMG_3964", ("q", 1.62, 2.36, 3.08), "2008"),
 "Lady2013": ("IMG_3959", ("q", 37.30, 38.54, 39.88), "2013a"),
 "Tyler":    ("IMG_3968", ("q", 0.86, 1.88, 3.02), "2009"),
 "RedShirt": ("IMG_3959", ("q", 30.05, 30.82, 31.85), "2014c"),
 "Stu":      ("IMG_3970", ("q", 0.00, 3.54, 4.82), "1998"),
}
HOLD = {"Jake": 5.6, "Jess": 21.1, "Rashid": 4.6, "Lady2013": 40.8, "Tyler": 4.1}   # vetted smiling frames just after the answer
AFTER = {"Adam": [(7.56, 8.42), (11.30, 11.52)]}      # Babi's "that's when I was born" ... "so old"
BABI_Q = ("IMG_3970", 2.14, 3.54)
WHITE, PINK = "1 1 1 1", "0.93 0.24 0.87 1"
CAPS = {   # captions on the first person of each project only (reference style)
 "Rick":  [("YO RICK", 43.76, 44.56), ("WHEN DID YOU", 44.56, 44.74), ("GRADUATE", 44.74, 45.02), ("HIGH SCHOOL?", 45.02, 46.20), ("2005", 46.27, 99)],
 "Allie": [("WHEN DID YOU", 6.50, 7.18), ("GRADUATE", 7.18, 7.50), ("HIGH SCHOOL?", 7.50, 8.10), ("2014", 12.40, 99)],
}

def pieces_for(name):
    c, spec, sk = PEOPLE[name]
    if name in BABI_EXACT:
        b = BABI_EXACT[name]
        return [("talk", a, e) for a, e in b["talk"]], b["hold"], b["hook"]
    if spec == "babi":
        a0 = q(onset(c, 8.52, back=0.3)); e0 = q(decay(c, 8.52) + 0.08)
        qlen = q(decay(BABI_Q[0], BABI_Q[2])) - q(onset(BABI_Q[0], BABI_Q[1]))
        ps = [("mute", a0 - qlen - q(0.2), a0), ("talk", a0, e0)]
        return ps, e0 + q(0.2), (F(SNAP[sk][0]).limit_denominator(1000), F(SNAP[sk][1]).limit_denominator(1000))
    _, qs, qe, ans, *ae = spec
    q1 = decay(c, qe) + 0.12
    a0 = max(onset(c, ans, back=0.4) - 0.04, q1)
    end = decay(c, ae[0] if ae else ans) + 0.08
    ps = [("talk", onset(c, qs), end)] if a0 - q1 < 0.35 else [("talk", onset(c, qs), q1), ("talk", a0, end)]
    ps = [(k, q(a), q(b)) for k, a, b in ps]
    h = HOLD.get(name); h = q(h) if h and ps[-1][2] - q(0.5) <= q(h) <= ps[-1][2] + q(0.8) else ps[-1][2] + q(0.2)
    ln = SONG_LONG if name == "Stu" else SNAP[sk][1]
    return ps, h, (F(SNAP[sk][0]).limit_denominator(1000), F(ln).limit_denominator(1000))
SONG_LONG = 3.0

def freeze_png(c, t):
    p = f"{D}/Cards/freeze_{c}_{float(t):.3f}.png"
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{float(t):.3f}", "-i", f"{D}/Clips/{c}.MOV", "-frames:v", "1", "-vf", "scale=1080:1920", p], check=True)
    return p
CANDS = [(590, 560), (120, 560), (590, 300), (120, 300), (120, 1060), (410, 1060)]   # beside the face first, then top, then chest
def auto_card(c, t):
    out = subprocess.run([FACEDET, freeze_png(c, t)], capture_output=True, text=True).stdout.split()
    boxes = [tuple(map(int, b.split(","))) for b in out if b.count(",") == 3 and b.replace(",", "").replace("-", "").isdigit()]
    def hit(x, y):
        return sum(max(0, min(x + 430, bx1 + 60) - max(x, bx0 - 60)) * max(0, min(y + 500, by1 + 80) - max(y, by0 - 120)) for bx0, by0, bx1, by1 in boxes)
    if boxes:   # prefer the side away from the biggest face
        bx0, by0, bx1, by1 = max(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
        side = CANDS[:] if (bx0 + bx1) / 2 < 540 else [CANDS[1], CANDS[0], CANDS[3], CANDS[2], CANDS[4], CANDS[5]]
    else: side = CANDS
    best = min(side, key=lambda p: (hit(*p) > 0, hit(*p), side.index(p)))
    return best, boxes

TITLE_UID = ".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"
POSKEY = "9999/999166631/999166633/1/100/101"
def title(tid, off, du, text, color):
    stroke = "0 0 0 1" if color == WHITE else "1 1 1 1"
    return (f'<title ref="eT" lane="2" offset="{r(off)}" name="Caption - {text}" start="3600s" duration="{r(du)}">'
            f'<param name="Position" key="{POSKEY}" value="0 -216"/><text><text-style ref="{tid}">{text}</text-style></text>'
            f'<text-style-def id="{tid}"><text-style font="Avenir Next Condensed" fontSize="78" fontFace="Heavy" fontColor="{color}" '
            f'strokeColor="{stroke}" strokeWidth="-3" shadowColor="0 0 0 0.6" shadowOffset="3 315" shadowBlurRadius="6" alignment="center"/>'
            f'</text-style-def></title>')

CARD_ASSETS, USED_SONGS, REPORT = {}, set(), {}
TID = [0]
def build_project(pname, order):
    spine, segs, off = [], [], F(0)
    for k, name in enumerate(order):
        c, _, sk = PEOPLE[name]
        ps, h, (h0, ln) = pieces_for(name)
        ln = q(ln)
        if name == "Rick": pos = BABI_EXACT[name]["card"]; boxes = []   # Babi placed this one himself
        else: pos, boxes = auto_card(c, h)
        cid = f"c_{name}"
        if cid not in CARD_ASSETS:
            png = f"{D}/Cards/V2 {name} {sk}.png"
            MC.place(MC.card(sk, SONGS[sk][1], SONGS[sk][0], MV[sk], "0:01", "%d:%02d" % divmod(int(probe(f'{D}/Songs/{sk}.m4a')), 60)), pos[0], pos[1], png)
            CARD_ASSETS[cid] = png
        USED_SONGS.add(sk); REPORT[name] = dict(song=SONGS[sk][1], hook=float(h0), len=float(ln), hold=float(h), card=pos, faces=boxes)
        for kind, a, b in ps:
            du = b - a; kids = ""
            if k == 0 and kind == "talk" and name in CAPS:
                for txt, w0, w1 in CAPS[name]:
                    o0 = max(q(w0) - q(0.05), a); o1 = min(q(w1), b) if w1 < 99 else b
                    if o1 > o0: TID[0] += 1; kids += title(f"t{TID[0]}", o0, o1 - o0, txt, PINK if txt[0].isdigit() else WHITE)
            if kind == "mute":
                qs, qe = q(onset(BABI_Q[0], BABI_Q[1])), q(decay(BABI_Q[0], BABI_Q[2]))
                lead = max(du - (qe - qs) - q(0.1), F(0))
                kids += f'<asset-clip ref="a_{BABI_Q[0]}" lane="-2" offset="{r(a + lead)}" name="Babi question (from Stu clip)" start="{r(qs)}" duration="{r(min(qe - qs, du))}" audioRole="dialogue"/>'
            vol = '<adjust-volume amount="-96dB"/>' if kind == "mute" else ""
            spine.append(f'<asset-clip ref="a_{c}" name="{c} {name}{"" if kind == "talk" else " (" + kind + ")"}" offset="{r(off)}" start="{r(a)}" duration="{r(du)}" tcFormat="NDF" audioRole="dialogue">{vol}{kids}</asset-clip>')
            segs.append(dict(c=c, kind=kind, a=float(a), du=float(du), name=name))
            assert du >= F(1, 6), (name, kind, float(du)); off += du
        # freeze + song + card start together, right as the answer ends
        tm = f'<timeMap><timept time="0s" value="{r(h)}" interp="linear"/><timept time="{r(h + ln)}" value="{r(h)}" interp="linear"/></timeMap>'
        spine.append(f'<asset-clip ref="a_{c}" name="{c} {name} (freeze)" offset="{r(off)}" start="{r(h)}" duration="{r(ln)}" tcFormat="NDF" audioRole="dialogue">{tm}'
                     f'<adjust-volume amount="-96dB"/>'
                     f'<asset-clip ref="s_{sk}" lane="-1" offset="{r(h)}" name="Music - {E(SONGS[sk][1])}" start="{r(q(h0))}" duration="{r(ln)}" audioRole="music"><adjust-volume amount="{GAIN[sk]}dB"/></asset-clip>'
                     f'<video ref="{cid}" lane="1" offset="{r(h)}" name="Card - {E(SONGS[sk][1])}" start="0s" duration="{r(ln)}"/></asset-clip>')
        segs.append(dict(c=c, kind="freeze", a=float(h), du=float(ln), name=name, sk=sk, hook=float(q(h0)), card=CARD_ASSETS[cid]))
        off += ln
        for a, b in AFTER.get(name, []):
            a, b = q(onset(c, a)), q(decay(c, b))
            spine.append(f'<asset-clip ref="a_{c}" name="{c} {name}" offset="{r(off)}" start="{r(a)}" duration="{r(b - a)}" tcFormat="NDF" audioRole="dialogue"/>')
            segs.append(dict(c=c, kind="talk", a=float(a), du=float(b - a), name=name)); off += b - a
    proj = (f'<project name="{pname}"><sequence format="r1" duration="{r(off)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>\n'
            + "\n".join(spine) + '\n</spine></sequence></project>')
    return proj, segs, off

FULL = ["Rick", "Allie", "Andrew", "Marcus", "Bex", "Jake", "Babi", "Adam", "Jess", "Rashid", "Lady2013", "Tyler", "RedShirt", "Stu"]
SHORT1 = ["Rick", "Andrew", "Marcus", "Babi", "Adam", "Jess", "Stu"]
SHORT2 = ["Allie", "Bex", "Jake", "Rashid", "Lady2013", "Tyler", "Stu"]
PROJECTS = [("Grad Year Songs V2", FULL), ("Grad Year Songs Short V1", SHORT1), ("Grad Year Songs Short V2", SHORT2)]
built = [(n, *build_project(n, o)) for n, o in PROJECTS]

res = ['<format id="r1" frameDuration="1/30s" width="1080" height="1920" colorSpace="1-1-1 (Rec. 709)"/>',
       '<format id="rv" frameDuration="1/60s" width="1080" height="1920" colorSpace="9-18-9 (Rec. 2020 HLG)"/>',
       '<format id="ri" name="FFVideoFormatRateUndefined" width="1080" height="1920" colorSpace="1-1-1 (Rec. 709)"/>',
       f'<effect id="eT" name="Basic Title" uid="{TITLE_UID}"/>']
clips = sorted(f[:-4] for f in os.listdir(f"{D}/Clips") if f.endswith(".MOV"))
for c in clips:
    res.append(f'<asset id="a_{c}" name="{c}" uid="{c}-grad" start="0s" duration="{r(probe(f"{D}/Clips/{c}.MOV"))}" hasVideo="1" format="rv" hasAudio="1" '
               f'videoSources="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="file://{quote(f"{D}/Clips/{c}.MOV")}"/></asset>')
for sk in sorted(USED_SONGS):
    res.append(f'<asset id="s_{sk}" name="{sk} {E(SONGS[sk][1])}" start="0s" duration="{r(probe(f"{D}/Songs/{sk}.m4a"))}" hasAudio="1" audioSources="1" audioChannels="2" '
               f'audioRate="48000"><media-rep kind="original-media" src="file://{quote(f"{D}/Songs/{sk}.m4a")}"/></asset>')
for cid, png in CARD_ASSETS.items():
    res.append(f'<asset id="{cid}" name="{E(os.path.basename(png)[:-4])}" start="0s" duration="0s" hasVideo="1" format="ri" videoSources="1">'
               f'<media-rep kind="original-media" src="file://{quote(png)}"/></asset>')
X = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n<fcpxml version="1.11"><resources>\n' + "\n".join(res) + '\n</resources>\n'
     '<event name="Dec 15 Grad Year Songs">' + "\n".join(p for _, p, _, _ in built) + '</event></fcpxml>\n')
out = f"{D}/XML/Grad Year Songs V2 + Shorts.fcpxml"; open(out, "w").write(X)
json.dump(dict(report=REPORT, projects={n: dict(segs=s, total=float(t)) for n, _, s, t in built}), open(f"{D}/XML/plan_v2.json", "w"), indent=1, default=str)
for n, _, _, t in built: print(f"{n}: {float(t):.2f}s")
for k, v in REPORT.items(): print(f'{k:9} {v["song"]:28} hook {v["hook"]:.2f} len {v["len"]:.2f} hold {v["hold"]:.2f} card {v["card"]} faces {v["faces"]}')
print(out)

if "--preview" in sys.argv:
    for n, _, segs, _ in built:
        tmp = f"{D}/XML/_prev_{n.replace(' ', '_')}"; os.makedirs(tmp, exist_ok=True); lst = []
        for i, s in enumerate(segs):
            ins = ["-ss", f'{s["a"]:.3f}', "-t", f'{(0.1 if s["kind"] == "freeze" else s["du"]):.3f}', "-i", f'{D}/Clips/{s["c"]}.MOV']
            v = '[0:v]format=yuv420p,scale=1080:1920,fps=30,setpts=PTS-STARTPTS'
            if s["kind"] == "freeze": v += f',trim=end_frame=1,tpad=stop_mode=clone:stop_duration={s["du"]:.3f}'
            fc = [v + f',trim=duration={s["du"]:.4f},setpts=PTS-STARTPTS[v0]',
                  f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={0 if s["kind"] in ("freeze", "mute") else 1},apad,atrim=duration={s["du"]:.4f}[a0]']
            if s["kind"] == "freeze":
                ins += ["-loop", "1", "-t", f'{s["du"]:.3f}', "-i", s["card"], "-ss", f'{s["hook"]:.3f}', "-t", f'{s["du"]:.3f}', "-i", f'{D}/Songs/{s["sk"]}.m4a']
                fc += ['[v0][1:v]overlay=0:0:shortest=1[v]', f'[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={GAIN[s["sk"]]}dB,apad,atrim=duration={s["du"]:.4f}[m]',
                       '[a0][m]amix=inputs=2:normalize=0[a]']
            elif s["kind"] == "mute":
                qs, qe = onset(BABI_Q[0], BABI_Q[1]), decay(BABI_Q[0], BABI_Q[2]); lead = max(s["du"] - (qe - qs) - 0.1, 0)
                ins += ["-ss", f"{qs:.3f}", "-t", f"{qe - qs:.3f}", "-i", f'{D}/Clips/{BABI_Q[0]}.MOV']
                fc += ['[v0]null[v]', f'[1:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(lead*1000)}|{int(lead*1000)},apad,atrim=duration={s["du"]:.4f}[qq]',
                       '[a0][qq]amix=inputs=2:normalize=0[a]']
            else: fc += ['[v0]null[v]', '[a0]anull[a]']
            o = f"{tmp}/{i:03d}.mp4"; lst.append(f"file '{o}'")
            rr = subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "22",
                                 "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", o], capture_output=True, text=True)
            assert rr.returncode == 0, (n, i, s, rr.stderr[-600:])
        open(f"{tmp}/list.txt", "w").write("\n".join(lst))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", f"{D}/XML/{n} preview.mp4"], check=True)
        print("preview", f"{D}/XML/{n} preview.mp4")
