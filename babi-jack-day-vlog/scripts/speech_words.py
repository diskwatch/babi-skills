"""Words heard in Babi's cut, in project time: each spine clip's window of its own RAW transcript (medium.en), plus
the compound clip (Kat) through its inner pieces. usage: speech_words.py <his.fcpxml> <event_dir> > words.json"""
import re,sys,json,os,xml.etree.ElementTree as ET
from fractions import Fraction as F
def t(s):
    if not s: return F(0)
    s=s.rstrip("s"); return F(*map(int,s.split("/"))) if "/" in s else F(s)
X,EV=sys.argv[1:3]; R=ET.parse(X).getroot()
names={a.get("id"):a.get("name") for a in R.iter() if a.get("id")}
media={m.get("id"):m for m in R.iter("media")}
def raw(n):
    p=f"{EV}/_pipeline/transcripts-medium/{n}.json"
    return [w for s in json.load(open(p)) for w in s["w"]] if os.path.exists(p) else []
def vol(c):
    v=c.find("adjust-volume"); return float(v.get("amount","0dB").rstrip("dB")) if v is not None and v.get("amount") else 0.0
out=[]
def take(n,src0,src1,proj0,who,ci):
    for w in raw(n):
        a,b,word=w
        if b-a>0.35: a=b-0.3                     # whisper stretches a word back over the pause before it
        if b-a<0.08: b=a+0.1                     # zero-length stamps ("gonna")
        ov=min(b,float(src1))-max(a,float(src0))
        if ov>=0.4*(b-a): out.append(dict(s=float(proj0+(F(a).limit_denominator(1000)-src0)),e=float(proj0+(F(b).limit_denominator(1000)-src0)),w=word.strip(),clip=ci,src=n,who=who,st=a))
seq=R.find(".//project/sequence"); spine=seq.find("spine")
clips=[c for c in spine if c.tag=="asset-clip"]
for ci,c in enumerate(clips):
    off,st,du=t(c.get("offset")),t(c.get("start")),t(c.get("duration"))
    if vol(c)>-60: take(names[c.get("ref")],st,st+du,off,"babi",ci)
    for rc in c.findall("ref-clip"):           # Kat cut-out (compound): its inner spine pieces
        ro,rs,rd=t(rc.get("offset")),t(rc.get("start")),t(rc.get("duration")); p0=off+(ro-st)
        for ic in media[rc.get("ref")].find(".//spine"):
            io,ist,idu=t(ic.get("offset")),t(ic.get("start")),t(ic.get("duration"))
            a=max(io,rs); b=min(io+idu,rs+rd)
            if a<b: take(names[ic.get("ref")],ist+(a-io),ist+(b-io),p0+(a-rs),"kat",ci)
out.sort(key=lambda w:w["s"]); json.dump(dict(clips=[dict(i=i,off=float(t(c.get("offset"))),dur=float(t(c.get("duration"))),name=names[c.get("ref")]) for i,c in enumerate(clips)],words=out),sys.stdout)
