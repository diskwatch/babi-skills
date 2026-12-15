"""Grad-year songs reel (copy of maria.wendt 'what year did you graduate high school', Dec 15 2026).
Per person: question -> year -> ~2 s of that year's hook + Spotify card. Captions on the first person only (as in the reference).
python3 build.py            -> XML/<PROJECT>.fcpxml + XML/plan.json + Cards/*.png
python3 build.py --preview  -> also XML/<PROJECT> preview.mp4 (SDR, no captions)"""
import subprocess, json, os, sys
import numpy as np
from fractions import Fraction as F
from urllib.parse import quote
import make_cards as MC
from html import escape as E
D = os.path.dirname(os.path.abspath(__file__))
PROJECT = "Grad Year Songs V1"
TB = 30
def q(x): return F(round(F(x) * TB), TB)
def r(f):
    f = F(f); return f"{f.numerator}/{f.denominator}s" if f.denominator != 1 else f"{f.numerator}s"

SONGS = {l.split("\t")[0]: l.rstrip("\n").split("\t")[1:] for l in open(f"{D}/Songs/songs.tsv")}   # key -> [artist, title]
HOOK = json.load(open(f"{D}/Songs/hooks.json"))       # key -> [hook start s, mv still s]
GAIN = json.load(open(f"{D}/Songs/gain.json")) if os.path.exists(f"{D}/Songs/gain.json") else {}
SONG_LEN = 2.2
LO, LR, HL, HR = (130, 1060), (400, 1060), (130, 270), (520, 270)   # card top-left (430x500)

# name, clip, pieces [(kind, a_word, b_word)], song key, card pos
#   kind: talk | mute (picture only, own audio off) ; a/b are whisper word starts, refined to RMS onset/decay
P = [   # (kind, question start word, question end word, answer word) ; answer None = one piece
 ("Rick",     "IMG_3959", [("talk", 43.76, 45.22, 46.42)], "2005", LO),
 ("Allie",    "IMG_3967", [("talk", 6.32, 7.74, None), ("talk", 10.74, 12.32, 12.76)], "2014a", HR),
 ("Andrew",   "IMG_3960", [("talk", 3.34, 5.20, 5.92)], "2003", LO),
 ("Marcus",   "IMG_3962", [("talk", 0.00, 2.52, 3.22)], "2020", HL),
 ("Bex",      "IMG_3967", [("talk", 0.96, 2.58, 3.62)], "1999", LO),
 ("Jake",     "IMG_3969", [("talk", 0.00, 2.44, 4.14)], "2014b", LO),
 ("Babi",     "IMG_3971", [("mute", 6.75, None, None), ("talk", 8.52, 8.52, None)], "2022", LO),
 ("Adam",     "IMG_3959", [("talk", 0.90, 3.12, 4.82)], "2004", LO),
 ("Jess",     "IMG_3967", [("talk", 17.04, 18.54, 20.28)], "2012", HL),
 ("Rashid",   "IMG_3964", [("talk", 0.92, 2.36, 3.08)], "2008", LO),
 ("Lady2013", "IMG_3959", [("talk", 37.30, 38.54, 39.88)], "2013a", LO),
 ("Tyler",    "IMG_3968", [("talk", 0.00, 1.88, 3.02)], "2009", LO),
 ("RedShirt", "IMG_3959", [("talk", 30.05, 30.82, 31.85)], "2014c", LO),
 ("Stu",      "IMG_3970", [("talk", 0.00, 3.54, 4.82)], "1998", LO),
]
AFTER = {"Adam": [("talk", 7.56, 8.42), ("talk", 11.30, 11.52)]}     # kept after the song (Babi: "that's when I was born" ... "so old")
ANS_END = {"Adam": 5.9}   # last answer word when it trails ("two thousand and... four")
HOLD = {"Rick": 46.6, "Allie": 13.6, "Andrew": 7.0, "Jess": 21.1, "Lady2013": 40.8, "Tyler": 3.8, "Bex": 5.0, "Jake": 5.6, "Rashid": 4.6, "Adam": 7.3}   # camera swings away after the answer: live until t, then freeze on t
BABI_Q = ("IMG_3970", 2.14, 3.54)    # Babi's own "what year did you graduate high school?" from the Stu clip, laid under his mute piece
# first-person captions (Rick): word groups as in the reference, year in pink
CAPS = [("YO RICK", 43.76, 44.56), ("WHEN DID YOU", 44.56, 44.74), ("GRADUATE", 44.74, 45.02), ("HIGH SCHOOL?", 45.02, 46.40), ("2005", 46.42, 99)]
WHITE, PINK = "1 1 1 1", "0.93 0.24 0.87 1"

def rms(path):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same"))[::160] + 1e-9)
RMS = {}
def R(c): return RMS.setdefault(c, rms(f"{D}/Clips/{c}.MOV"))
def onset(c, t, thr=-42):
    """speech onset near whisper word t: first frame > thr after >= 40 ms quiet, in t-0.5..t+0.3, minus 0.05"""
    x = R(c)
    for i in range(max(int((t - 0.5) * 100), 4), int((t + 0.3) * 100)):
        if x[i] > thr and (x[i - 4:i] < thr).all():
            return max(i / 100 - 0.05, 0)
    return max(t - 0.06, 0)
def decay(c, t, thr=-42):
    """end of the word starting at t: first point after t+0.1 followed by 150 ms below thr, + 0.04"""
    x = R(c); i = int(t * 100) + 10
    while i < len(x) - 15 and not (x[i:i + 15] < thr).all(): i += 1
    return min(i / 100 + 0.04, len(x) / 100)
def probe(p):
    return F(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()).limit_denominator(6000)

TITLE_UID = ".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"
POSKEY = "9999/999166631/999166633/1/100/101"
def title(tid, off, du, text, color, size=78, y=-216):
    stroke = "0 0 0 1" if color == WHITE else "1 1 1 1"
    return (f'<title ref="eT" lane="2" offset="{r(off)}" name="Caption - {text}" start="3600s" duration="{r(du)}">'
            f'<param name="Position" key="{POSKEY}" value="0 {y}"/><text><text-style ref="{tid}">{text}</text-style></text>'
            f'<text-style-def id="{tid}"><text-style font="Avenir Next Condensed" fontSize="{size}" fontFace="Heavy" fontColor="{color}" '
            f'strokeColor="{stroke}" strokeWidth="-3" shadowColor="0 0 0 0.6" shadowOffset="3 315" shadowBlurRadius="6" alignment="center"/>'
            f'</text-style-def></title>')

spine, plan, segs, off, nt = [], [], [], F(0), 0
for k, (name, c, talk, sk, pos) in enumerate(P):
    cd = float(probe(f"{D}/Clips/{c}.MOV"))
    pieces = []
    for kind, a, qe, ans in talk:
        if kind == "mute": pieces.append(["mute", a, None]); continue
        if ans is None: pieces.append(["talk", onset(c, a), decay(c, qe)]); continue
        q1, a0 = decay(c, qe) + 0.12, onset(c, ans) - 0.08          # keep a short beat of thinking (tight jump cut)
        if a0 - q1 < 0.35: pieces.append(["talk", onset(c, a), decay(c, ANS_END.get(name, ans)) + 0.08])
        else: pieces += [["talk", onset(c, a), q1], ["talk", a0, decay(c, ANS_END.get(name, ans)) + 0.08]]
    for i, p in enumerate(pieces):           # mute piece runs up to the next piece
        if p[2] is None: p[2] = pieces[i + 1][1]
    s0 = pieces[-1][2]; want = SONG_LEN + (0.8 if k == len(P) - 1 else 0)
    avail = cd - 0.05 - s0
    if name in HOLD:
        speed, h = 1.0, HOLD[name]
        if h - s0 >= 0.25: pieces.append(["song", s0, h]); pieces.append(["hold", h, h + want - (h - s0)])
        else: pieces.append(["hold", h, h + want])
    else:
        speed = 1.0 if avail >= want else max(round(avail / want, 3), 0.5)
        pieces.append(["song", s0, s0 + want * speed])
    song_len = F(round(want * 30), 30); song_done = False
    for kind, a, b in AFTER.get(name, []):  # noqa
        pieces.append(["talk", onset(c, a), decay(c, b)])
    for kind, a, b in pieces:
        st, src = q(a), q(b) - q(a)
        spd = F(speed).limit_denominator(1000)
        du = q(src / spd) if kind == "song" else src
        kids, tm, start = "", "", st
        if kind == "hold":
            tm = f'<timeMap><timept time="0s" value="{r(st)}" interp="linear"/><timept time="{r(st + du)}" value="{r(st)}" interp="linear"/></timeMap>'
        if kind == "song" and spd != 1:
            start = q(st / spd); end = start + du
            tm = f'<timeMap><timept time="0s" value="0s" interp="linear"/><timept time="{r(end)}" value="{r(end * spd)}" interp="linear"/></timeMap>'
        if kind in ("song", "hold") and not song_done:
            song_done = True; full = song_len
            h0 = q(F(HOOK[sk][0]).limit_denominator(1000)); g = GAIN.get(sk, -8)
            png = f"{D}/Cards/{k+1:02d} {name} {sk}.png"
            MC.place(MC.card(sk, SONGS[sk][1], SONGS[sk][0], HOOK[sk][1], "0:01", "%d:%02d" % divmod(int(probe(f'{D}/Songs/{sk}.m4a')), 60)), pos[0], pos[1], png)
            g = min(g, 6)
            kids += (f'<video ref="c{k}" lane="1" offset="{r(start)}" name="Card - {E(SONGS[sk][1])}" start="0s" duration="{r(full)}"/>'
                     f'<asset-clip ref="s_{sk}" lane="-1" offset="{r(start)}" name="Music - {E(SONGS[sk][1])}" start="{r(h0)}" duration="{r(full)}" audioRole="music">'
                     f'<adjust-volume amount="{g}dB"/></asset-clip>')
            plan.append(dict(n=k + 1, name=name, clip=c, artist=SONGS[sk][0], song=SONGS[sk][1], key=sk, hook=HOOK[sk][0], gain=min(g, 6),
                             card=png, pos=pos, at=round(float(off), 2), len=round(float(full), 2), speed=speed))
        if k == 0 and kind == "talk":
            for txt, w0, w1 in [(t, a0, b0) for t, a0, b0 in CAPS]:
                o0, o1 = q(max(w0 - 0.05, a)) - st, (q(min(w1, b)) - st if w1 < 99 else src)
                if o1 > o0:
                    nt += 1; kids += title(f"t{nt}", st + o0, o1 - o0, txt, PINK if txt[0].isdigit() else WHITE)
        if name == "Babi" and kind == "mute":
            qa, qb = BABI_Q[1], BABI_Q[2]
            qs, qd = q(onset(BABI_Q[0], qa)), q(decay(BABI_Q[0], qb)) - q(onset(BABI_Q[0], qa))
            lead = max(du - qd - q(0.1), F(0))
            kids += (f'<asset-clip ref="a_{BABI_Q[0]}" lane="-2" offset="{r(st + lead)}" name="Babi question (from Stu clip)" start="{r(qs)}" duration="{r(min(qd, du))}" audioRole="dialogue"/>')
        vol = {"song": '<adjust-volume amount="-20dB"/>', "hold": '<adjust-volume amount="-96dB"/>', "mute": '<adjust-volume amount="-96dB"/>'}.get(kind, "")
        spine.append(f'<asset-clip ref="a_{c}" name="{c} {name}{"" if kind == "talk" else " (" + kind + ")"}" offset="{r(off)}" start="{r(start)}" duration="{r(du)}" '
                     f'tcFormat="NDF" audioRole="dialogue">{tm}{vol}{kids}</asset-clip>')
        segs.append(dict(c=c, kind=kind, a=float(st), src=float(src), du=float(du), off=float(off), name=name, k=k, sk=sk))
        assert du >= F(1, 4) or kind == "talk" and du >= F(1, 6), (name, kind, float(du))
        off += du
TOTAL = off

# resources
fmt = ['<format id="r1" frameDuration="1/30s" width="1080" height="1920" colorSpace="1-1-1 (Rec. 709)"/>',
       '<format id="rv" frameDuration="1/60s" width="1080" height="1920" colorSpace="9-18-9 (Rec. 2020 HLG)"/>',
       '<format id="ri" name="FFVideoFormatRateUndefined" width="1080" height="1920" colorSpace="1-1-1 (Rec. 709)"/>',
       f'<effect id="eT" name="Basic Title" uid="{TITLE_UID}"/>']
clips = sorted(f[:-4] for f in os.listdir(f"{D}/Clips") if f.endswith(".MOV"))
for c in clips:   # every clip in the folder, so Babi can browse alternates
    fmt.append(f'<asset id="a_{c}" name="{c}" uid="{c}-grad" start="0s" duration="{r(probe(f"{D}/Clips/{c}.MOV"))}" hasVideo="1" format="rv" hasAudio="1" '
               f'videoSources="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="file://{quote(f"{D}/Clips/{c}.MOV")}"/></asset>')
for sk in sorted({p["key"] for p in plan}):
    fmt.append(f'<asset id="s_{sk}" name="{sk} {E(SONGS[sk][1])}" start="0s" duration="{r(probe(f"{D}/Songs/{sk}.m4a"))}" hasAudio="1" audioSources="1" audioChannels="2" '
               f'audioRate="48000"><media-rep kind="original-media" src="file://{quote(f"{D}/Songs/{sk}.m4a")}"/></asset>')
for k, p in enumerate(plan):
    fmt.append(f'<asset id="c{p["n"]-1}" name="{os.path.basename(p["card"])[:-4]}" start="0s" duration="0s" hasVideo="1" format="ri" videoSources="1">'
               f'<media-rep kind="original-media" src="file://{quote(p["card"])}"/></asset>')
event_clips = "".join(f'<asset-clip ref="a_{c}" name="{c}" start="0s" duration="{r(probe(f"{D}/Clips/{c}.MOV"))}" format="rv" tcFormat="NDF" audioRole="dialogue"/>' for c in clips)
X = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n<fcpxml version="1.11"><resources>\n' + "\n".join(fmt) + '\n</resources>\n'
     f'<event name="Dec 15 Grad Year Songs">{event_clips}'
     f'<project name="{PROJECT}"><sequence format="r1" duration="{r(TOTAL)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>\n'
     + "\n".join(spine) + '\n</spine></sequence></project></event></fcpxml>\n')
os.makedirs(f"{D}/XML", exist_ok=True)
out = f"{D}/XML/{PROJECT}.fcpxml"; open(out, "w").write(X)
json.dump(dict(plan=plan, segs=segs, total=float(TOTAL)), open(f"{D}/XML/plan.json", "w"), indent=1)
print(f"{len(plan)} people, total {float(TOTAL):.2f}s -> {out}")
for p in plan: print(f'{p["n"]:2} {p["name"]:9} {p["key"]:6} {p["song"]:28} at {p["at"]:6.2f} len {p["len"]} speed {p["speed"]}')

if "--preview" in sys.argv:
    # SDR preview (timing check only): each piece rendered on its own, then concatenated. No captions.
    tmp = f"{D}/XML/_prev"; os.makedirs(tmp, exist_ok=True)
    hooks = {p["n"] - 1: p for p in plan}; into = {}; lst = []
    tm = "format=yuv420p"
    for i, s in enumerate(segs):
        sp = s["src"] / s["du"] if s["kind"] != "hold" else 1
        ins = ["-ss", f'{s["a"]:.3f}', "-t", f'{(0.2 if s["kind"] == "hold" else s["src"]):.3f}', "-i", f'{D}/Clips/{s["c"]}.MOV']
        v = f'[0:v]{tm},scale=1080:1920,fps=30,setpts=(PTS-STARTPTS)/{sp:.4f}'
        if s["kind"] == "hold": v += f',trim=end_frame=1,tpad=stop_mode=clone:stop_duration={s["du"]:.3f}'
        fc = [v + f',trim=duration={s["du"]:.4f},setpts=PTS-STARTPTS[v]']
        vol = {"song": 0.1, "mute": 0.0, "hold": 0.0}.get(s["kind"], 1.0)
        fc.append(f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},atempo={max(sp,0.5):.4f},apad,atrim=duration={s["du"]:.4f}[a]')
        if s["kind"] == "mute" and s["name"] == "Babi":
            qs0, qe0 = onset(BABI_Q[0], BABI_Q[1]), decay(BABI_Q[0], BABI_Q[2])
            ins += ["-ss", f"{qs0:.3f}", "-t", f"{qe0-qs0:.3f}", "-i", f'{D}/Clips/{BABI_Q[0]}.MOV']
            lead = max(s["du"] - (qe0 - qs0) - 0.1, 0)
            fc[1] = fc[1].replace("[a]", "[a0]")
            fc += [f'[1:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(lead*1000)}|{int(lead*1000)},apad,atrim=duration={s["du"]:.4f}[qq]', '[a0][qq]amix=inputs=2:normalize=0[a]']
        if s["kind"] in ("song", "hold"):
            p = hooks[s["k"]]; o = into.get(s["k"], 0.0); into[s["k"]] = o + s["du"]
            ins += ["-loop", "1", "-t", f'{s["du"]:.3f}', "-i", p["card"], "-ss", f'{p["hook"] + o:.3f}', "-t", f'{s["du"]:.3f}', "-i", f'{D}/Songs/{p["key"]}.m4a']
            fc[0] = fc[0].replace("[v]", "[v0]"); fc[1] = fc[1].replace("[a]", "[a0]")
            fc += ['[v0][1:v]overlay=0:0:shortest=1[v]',
                   f'[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={p["gain"]}dB,apad,atrim=duration={s["du"]:.4f}[m]',
                   '[a0][m]amix=inputs=2:normalize=0[a]']
        out = f"{tmp}/{i:03d}.mp4"; lst.append(f"file '{out}'")
        rr = subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "21",
                        "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out], capture_output=True, text=True)
        assert rr.returncode == 0, (i, s, rr.stderr[-800:])
    open(f"{tmp}/list.txt", "w").write("\n".join(lst))
    prev = f"{D}/XML/{PROJECT} preview.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", prev], check=True)
    print("preview", prev)
