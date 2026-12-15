"""Render a grad-year-songs project from an FCPXML to MP4 without Final Cut (Dec 15 2026).
Handles: spine asset-clips (normal or timeMap freeze), adjust-volume, connected music (asset-clip lane<0),
card stills (video lane>0), ref-clip compounds (card + music inside), Basic Title captions.
HLG -> 709 with the shake-hands fcp_hlg.cube (fitted on Babi's FCP export).
usage: python render_grad.py <file.fcpxml> "<project name>" <out.mp4> <workdir>"""
import sys, os, subprocess, xml.etree.ElementTree as ET
from fractions import Fraction as F
from urllib.parse import unquote
from PIL import Image, ImageDraw, ImageFont, ImageFilter

src, pname, outp, W = sys.argv[1:5]
os.makedirs(W, exist_ok=True)
CUBE = "/Volumes/4TBSSD_4/Babi NR Content/Media/OFFICE/Nov 18 shake hands with.../XML/fcp_hlg.cube"
FPS = 30
t = lambda x: F(x.rstrip("s")) if x else F(0)
root = ET.parse(src).getroot()
assets, medias = {}, {}
for a in root.find("resources"):
    if a.tag == "asset": assets[a.get("id")] = unquote(a.find("media-rep").get("src").replace("file://", ""))
    if a.tag == "media": medias[a.get("id")] = a
proj = next(p for p in root.iter("project") if p.get("name") == pname)
seq = proj.find("sequence"); TOTAL = t(seq.get("duration"))

# ---------- captions ----------
def font(size):
    for i in range(20):
        try:
            f = ImageFont.truetype("/System/Library/Fonts/Avenir Next Condensed.ttc", size, index=i)
            if f.getname()[1] == "Heavy": return f
        except Exception: pass
    raise SystemExit("Avenir Next Condensed Heavy not found")
PX_PER_PT = 36 / (0.708 * 30)          # shake-hands calibration: FCP size 30 -> 36 px cap height
def cap_png(text, size, col, path, ypos):
    f = font(round(size * PX_PER_PT)); im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f); hb = f.getbbox("H"); cy = 1341 + (-216 - ypos) * 2.0   # -216 -> cap centre ~1341
    x, y = 540 - w / 2, cy - (hb[1] + hb[3]) / 2; sw = max(2, round(size * PX_PER_PT * 0.045))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 3, y + 3), text, font=f, fill=(0, 0, 0, 153), stroke_width=sw, stroke_fill=(0, 0, 0, 153))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d.text((x, y), text, font=f, fill=col, stroke_width=sw, stroke_fill=(0, 0, 0, 255)); im.save(path)

def eval_tm(tm, x):
    pts = [(t(p.get("time")), t(p.get("value"))) for p in tm.findall("timept")]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= x <= b: return va + (vb - va) * (x - a) / (b - a) if b > a else va
    return pts[-1][1]

def vol(el):
    av = el.find("adjust-volume"); return float(av.get("amount").rstrip("dB")) if av is not None else 0.0

segs = []
for i, c in enumerate(seq.find("spine")):
    off, st, du = t(c.get("offset")), t(c.get("start")), t(c.get("duration"))
    tm = c.find("timeMap")
    if tm is not None:
        v0, v1 = eval_tm(tm, st), eval_tm(tm, st + du)
        mode = ("freeze", v0) if v0 == v1 else ("play", v0)
        assert v0 == v1 or abs((v1 - v0) - du) < F(1, 30), (c.get("name"), float(v0), float(v1))
    else: mode = ("play", st)
    over, music = [], []
    def kids(parent, pstart, base):   # base = time of parent-start within this segment
        for k in parent:
            ko, kd = t(k.get("offset")), t(k.get("duration")); rel = base + ko - pstart
            if k.tag == "video": over.append((assets[k.get("ref")], rel, kd)); kids(k, t(k.get("start")), rel)
            elif k.tag == "asset-clip" and int(k.get("lane", "0")) < 0: music.append((assets[k.get("ref")], t(k.get("start")), rel, kd, vol(k)))
            elif k.tag == "ref-clip":
                ms = medias[k.get("ref")].find("sequence/spine")
                kids(ms, t(k.get("start")), rel)
            elif k.tag == "title":
                ts = k.find(".//text-style-def/text-style"); txt = "".join(k.find("text").itertext())
                pos = float(next(p.get("value") for p in k.findall("param") if p.get("name") == "Position").split()[1])
                col = tuple(round(float(x) * 255) for x in ts.get("fontColor").split()[:3]) + (255,)
                pth = os.path.join(W, f"cap_{i}_{len(over)}.png"); cap_png(txt, float(ts.get("fontSize")), col, pth, pos)
                over.append((pth, rel, kd))
    kids(c, st, F(0))
    segs.append(dict(name=c.get("name"), file=assets[c.get("ref")], mode=mode, du=du, gain=vol(c), over=over, music=music))

parts = []
for i, s in enumerate(segs):
    o = os.path.join(W, f"seg{i:03d}.mov"); parts.append(o); du = float(s["du"])
    kind, v = s["mode"]; args, fc = [], []
    if kind == "freeze":
        fr = os.path.join(W, f"fr{i:03d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{float(v):.4f}", "-i", s["file"], "-frames:v", "1",
                        "-vf", f"scale=1080:1920,format=rgb24,lut3d=file='{CUBE}'", fr], check=True)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{du:.5f}", "-i", fr]
        fc.append(f"[0:v]fps={FPS},format=rgba[b0]")
        args += ["-f", "lavfi", "-t", f"{du:.5f}", "-i", "anullsrc=r=48000:cl=stereo"]
    else:
        args += ["-ss", f"{float(v):.5f}", "-t", f"{du:.5f}", "-i", s["file"]]
        fc.append(f"[0:v]fps={FPS},setpts=PTS-STARTPTS,scale=1080:1920,format=rgb24,lut3d=file='{CUBE}',format=rgba[b0]")
        args += ["-ss", f"{float(v):.5f}", "-t", f"{du:.5f}", "-i", s["file"]]
    fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,volume={s['gain']}dB,apad=whole_dur={du:.5f},atrim=duration={du:.5f}[a0]")
    n = 2; cur = "b0"
    for j, (png, rel, kd) in enumerate(s["over"]):
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{du:.5f}", "-i", png]
        a, b = float(rel), float(rel + kd)
        fc.append(f"[{n}:v]format=rgba[o{j}]"); fc.append(f"[{cur}][o{j}]overlay=0:0:enable='between(t,{a:.4f},{b - 0.001:.4f})'[b{j+1}]"); cur = f"b{j+1}"; n += 1
    al = ["[a0]"]
    for j, (mf, mst, rel, kd, db) in enumerate(s["music"]):
        args += ["-ss", f"{float(mst):.5f}", "-t", f"{float(kd):.5f}", "-i", mf]
        fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db}dB,adelay={int(float(rel)*1000)}:all=1[m{j}]"); al.append(f"[m{j}]"); n += 1
    fc.append("".join(al) + f"amix=inputs={len(al)}:duration=first:normalize=0,atrim=duration={du:.5f}[aout]" if len(al) > 1 else "[a0]anull[aout]")
    fc.append(f"[{cur}]trim=duration={du:.5f},format=yuv420p[vout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
                    "-t", f"{du:.5f}", "-c:v", "prores_ks", "-profile:v", "2", "-c:a", "pcm_s16le", o], check=True)
    print(f"{i:2d} {s['name']:<28} {kind:6} {du:5.2f}s overlays={len(s['over'])} music={len(s['music'])}", flush=True)

lst = os.path.join(W, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-t", f"{float(TOTAL):.5f}",
                "-c:v", "libx264", "-preset", "medium", "-b:v", "15M", "-maxrate", "20M", "-bufsize", "30M", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", outp], check=True)
print(f"{outp}: {float(TOTAL):.2f}s, {len(segs)} pieces")
