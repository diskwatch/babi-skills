"""Small Collins-style speech captions (lowercase, <=4 words / 24 chars, Helvetica Neue Bold 28, soft shadow, no outline)
on Babi's export. Each caption lives inside one spine clip. usage: add_speech_captions.py <in.fcpxml> <words.json> <out> """
import re,sys,json,html
from fractions import Fraction as F
src,wj,out=sys.argv[1:4]; X=open(src).read(); D=json.load(open(wj))
POS="-2.27443 -222"                # x of his time cards; one fixed height under them
SKIP_CLIPS={"IMG_4451","IMG_4494"} # friend chatter while dressing, a stranger at the summit
DROP={("IMG_4516","five")}
KAT_FROM=12.0   # Kat: start on "so you'll have..." (the words before are cut off in his edit)
FIX={"gill":"mcgill","pat":"kat","bobby":"babi"}
BAD_END={"the","a","of","in","to","and","my","i","i'm","on","is","kind","than","so","some","where","have","that"}
cl={c["i"]:c for c in D["clips"]}
# phrasing written by hand (how he'd read it); times from the words heard in his cut (speech_words.py)
P=json.load(open(sys.argv[4])) if len(sys.argv)>4 else []
fr=lambda x:F(round(F(x).limit_denominator(100000)*30),30)
def r(x):
    x=F(x); return f"{x.numerator}/{x.denominator}s" if x.denominator!=1 else f"{x.numerator}s"
def clip_at(t): return max((c for c in cl.values() if c["off"]<=t+0.05),key=lambda c:c["off"])
caps=[]
for k,(s0,e0,txt) in enumerate(P):
    nxt=P[k+1][0] if k+1<len(P) else 1e9
    home=clip_at((s0+e0)/2)                       # the clip most of the phrase is in
    s1=max(s0,home["off"]) if s0<home["off"] and home["off"]-s0<0.4 else s0
    e1=min(max(e0+0.25,s1+8/30) if nxt-e0>0.6 else nxt, nxt)
    last=max((c for c in cl.values() if c["off"]<=e0-0.15),key=lambda c:c["off"]); e1=min(e1,last["off"]+last["dur"])     # never run past the clip the last word is in
    for c in sorted(cl.values(),key=lambda c:c["off"]):   # split at cuts: one title per clip it crosses
        a,b=fr(max(s1,c["off"])),fr(min(e1,c["off"]+c["dur"]))
        if b-a>=F(4,30): caps.append((a,b,txt,c["i"]))
# insert: each caption into its spine clip (after conform-rate/adjust-*, with the other connected items)
sp0=X.index("<spine>",X.index("<project ")); spans=[]
pat=re.compile(r'<asset-clip ref="[^"]+" offset="([^"]+)" name="[^"]*" start="([^"]+)" duration="([^"]+)"[^>]*?(/?)>')
depth=0; tops=[]
for m in re.finditer(r'<(/?)(asset-clip|ref-clip|title|spine)\b[^>]*?(/?)>',X[sp0:]):
    if m.group(2)=="spine":
        if m.group(1): break
        continue
    if m.group(1): depth-=1; continue
    if depth==0 and m.group(2)=="asset-clip": tops.append(sp0+m.start())
    if not m.group(3): depth+=1
assert len(tops)==len(cl),(len(tops),len(cl))
def t(s): s=s.rstrip("s"); return F(*map(int,s.split("/"))) if "/" in s else F(s)
ins={}
for n,(a,b,txt,ci) in enumerate(caps):
    m=pat.match(X,tops[ci]); off,st=t(m.group(1)),t(m.group(2))
    xml=(f'<title ref="rSpT" lane="6" offset="{r(st+a-off)}" name="{html.escape(txt)}" start="3600s" duration="{r(b-a)}">'
         f'<param name="Position" key="9999/999166631/999166633/1/100/101" value="{POS}"/><param name="Flatten" key="9999/999166631/999166633/2/351" value="1"/>'
         f'<param name="Alignment" key="9999/999166631/999166633/2/354/999169573/401" value="1 (Center)"/><text><text-style ref="sp{n}">{html.escape(txt,quote=False)}</text-style></text>'
         f'<text-style-def id="sp{n}"><text-style font="Helvetica Neue" fontSize="28" fontFace="Bold" fontColor="1 1 1 1" shadowColor="0 0 0 0.75" shadowOffset="4 315" shadowBlurRadius="8" alignment="center"/></text-style-def></title>')
    ins.setdefault(ci,[]).append(xml)
Y=X
for ci in sorted(ins,key=lambda i:-tops[i]):
    m=pat.match(Y,tops[ci])
    if m.group(4):                                  # self-closing clip
        Y=Y[:m.start()]+m.group(0)[:-2]+">"+"".join(ins[ci])+"</asset-clip>"+Y[m.end():]
    else:                                           # after its leading conform-rate / adjust-* elements
        p=m.end()
        while True:
            q=re.match(r'\s*<(conform-rate|timeMap|adjust-[\w-]+)\b[^>]*?/>',Y[p:]) or re.match(r'\s*<(adjust-[\w-]+)\b[^>]*>.*?</\1>',Y[p:],re.S)
            if not q: break
            p+=q.end()
        Y=Y[:p]+"".join(ins[ci])+Y[p:]
assert 'id="rSpT"' not in X
Y=Y.replace("</resources>",'<effect id="rSpT" name="Basic Title" uid=".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"/></resources>',1)
open(out,"w").write(Y)
for a,b,txt,ci in caps: print(f"{float(a):6.2f}-{float(b):6.2f} {cl[ci]['name']:9} {txt}")
