"""Babi's re-edit (his Export XML) + time cards, hook header, place pops with SFX. Changes nothing else.
usage: add_captions.py <his Info.fcpxml> <out.fcpxml> <event_dir>"""
import re,sys,html,subprocess,json
from fractions import Fraction as F
from urllib.parse import quote
src,out,EV=sys.argv[1:4]; X=open(src).read()
def t(s): s=s.rstrip("s"); return F(*map(int,s.split("/"))) if "/" in s else F(s)
def r(x):
    x=F(x).limit_denominator(48000*1001)
    return f"{x.numerator}/{x.denominator}s" if x.denominator!=1 else f"{x.numerator}s"
fr=lambda x:F(round(F(x)*30),30)
HEADER="POV: running a half marathon\naround Montreal on my birthday"
POIS=[(0.67,"📍 Old Port",-132),(1.23,"📍 McGill",-192),(2.13,"📍 Mount Royal",-252)]
END_POI=3.30
CARDS=[(11.53,"1:05 pm","Local route recommendation"),(14.77,"2:17 pm","New friend"),(17.00,"2:26 pm","Old Port"),
 (19.30,"2:30 pm","Old Montreal"),(20.63,"2:36 pm","Donut break"),(23.93,"2:57 pm","Halfway: 11 km"),(26.33,"2:57 pm","McGill"),(29.63,"2:58 pm","McGill"),
 (30.67,"3:03 pm","Mount Royal"),(33.07,"3:06 pm","Almost die on stairs"),(34.20,"3:08 pm","Chalet du Mont-Royal"),(36.90,"3:09 pm","Chalet du Mont-Royal"),
 (37.83,"3:09 pm","Finally summited"),(42.33,"3:16 pm","Descent"),(43.17,"3:28 pm","Is this cheating?"),(44.23,"3:33 pm","Is this cheating?"),(45.03,None,None),(46.83,"3:38 pm","Rejection"),(47.50,"4:24 pm","Finally done")]
REWIND=["1:42 pm","1:38 pm","1:33 pm","1:27 pm","1:21 pm","1:15 pm","1:10 pm","1:07 pm"]   # 2 frames each, then "1:05 pm / Kat's route"
MAP_TOP=(11.53,14.77)            # Kat's cut-out sits low here, so the card goes high
POP_SRC,SCR_SRC=F(997,1000),F(63,10)
# ---- spine clips (project time -> clip)
seq=re.search(r"<sequence [^>]*duration=\"([^\"]+)\"",X[X.index("<project "):]); TOT=t(seq.group(1))
sp_start=X.index("<spine>",X.index("<project ")); sp_end=X.index("</spine>",sp_start)
clips=[]; depth=0
for m in re.finditer(r"<(/?)(asset-clip|ref-clip|clip|gap|title|spine)\b([^>]*?)(/?)>",X[sp_start:sp_end]):
    close,tag,attrs,selfc=m.groups(); pos=sp_start+m.start()
    if tag=="spine": continue
    if close: depth-=1; continue
    if depth==0:
        a=dict(re.findall(r'(\w+)="([^"]*)"',attrs)); clips.append(dict(off=t(a["offset"]),start=t(a.get("start","0s")),dur=t(a["duration"]),pos=pos,end_tag=None,self=bool(selfc)))
    if not selfc: depth+=1
for c in clips:                                   # where each top-level clip's element ends
    s=c["pos"]; d=0
    for m in re.finditer(r"<(/?)(asset-clip|ref-clip|clip|gap|title|spine)\b[^>]*?(/?)>",X[s:]):
        if m.group(3): 
            if d==0: c["end"]=s+m.end(); break
            continue
        d+=-1 if m.group(1) else 1
        if d==0: c["end"]=s+m.start(); break
def host(T):
    return max((c for c in clips if c["off"]<=T+F(1,1000)),key=lambda c:c["off"])
adds={}                                          # clip index -> xml to append inside it
def attach(T,xml):
    c=host(T); i=clips.index(c); adds.setdefault(i,[]).append(xml.replace("@OFF@",r(c["start"]+fr(T)-c["off"])))
n=[0]
def title(T,dur,text,y,size,face,lane,stroke=False,pop=False,x=0):
    n[0]+=1; k=n[0]; tx=html.escape(text,quote=False)
    st=' strokeColor="0 0 0 1" strokeWidth="-2"' if stroke else ""
    anim=""
    if pop:   # quick pop-in: 0.5 -> 1.12 -> 1.0 over 6 frames
        kf=[(0,"0.5 0.5"),(F(3,30),"1.12 1.12"),(F(6,30),"1 1")]
        anim='<adjust-transform><param name="scale"><keyframeAnimation>'+"".join(f'<keyframe time="{r(F(3600)+a)}" value="{v}"/>' for a,v in kf)+'</keyframeAnimation></param></adjust-transform>'
    attach(T,f'<title ref="rCapT" lane="{lane}" offset="@OFF@" name="{html.escape(text.replace(chr(10)," "))}" start="3600s" duration="{r(fr(dur))}">'
       f'<param name="Position" key="9999/999166631/999166633/1/100/101" value="{x} {y}"/><param name="Flatten" key="9999/999166631/999166633/2/351" value="1"/>'
       f'<param name="Alignment" key="9999/999166631/999166633/2/354/999169573/401" value="1 (Center)"/><text><text-style ref="cts{k}">{tx}</text-style></text>'
       f'<text-style-def id="cts{k}"><text-style font="Helvetica Neue" fontSize="{size}" fontFace="{face}" fontColor="1 1 1 1"{st} shadowColor="0 0 0 0.75" shadowOffset="4 315" shadowBlurRadius="8" alignment="center"/></text-style-def>{anim}</title>')
def sfx(T,ref,s,d,db):
    attach(T,f'<asset-clip ref="{ref}" lane="-2" offset="@OFF@" name="{ "Pop" if ref=="rCapPop" else "Rewind"}" start="{r(s)}" duration="{r(d)}" audioRole="effects"><adjust-volume amount="{db}dB"/></asset-clip>')
# hook: header + three places, each popping in with a pop sound
title(0,END_POI+F(217,100),HEADER,385,36,"Bold",4,stroke=True)
for k,(T,txt,y) in enumerate(POIS):
    title(T,END_POI-T,txt,y,34,"Bold",5+k,pop=True); sfx(T,"rCapPop",POP_SRC,F(12,100),-14)
# time cards: the time each clip was filmed + what's happening
for k,(T,tm,lab) in enumerate(CARDS):
    E=CARDS[k+1][0] if k+1<len(CARDS) else TOT
    if tm is None: continue      # no card here
    y=250 if MAP_TOP[0]<=T<MAP_TOP[1] else -232
    if T==MAP_TOP[0]:                          # the clock runs back to when Kat showed the route
        for j,tt in enumerate(REWIND): title(T+j*F(2,30),F(2,30),tt+"\n"+lab,y,28,"Medium",3)
        sfx(T,"rCapScr",SCR_SRC,F(len(REWIND)*2,30)+F(3,30),-10); T=T+len(REWIND)*F(2,30)
    title(T,E-fr(T),tm+"\n"+lab,y,28,"Medium",3)
# ---- write
res=('<effect id="rCapT" name="Basic Title" uid=".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"/>'
 f'<asset id="rCapPop" name="Censor pop sound" start="0s" duration="{r(F(int(float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",EV+"/Sound/Censor pop sound.mp3"]))*48000),48000))}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="file://{quote(EV+"/Sound/Censor pop sound.mp3")}"/></asset>'
 f'<asset id="rCapScr" name="Record scratch" start="0s" duration="{r(F(int(float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",EV+"/Sound/Record scratch.mp3"]))*48000),48000))}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="file://{quote(EV+"/Sound/Record scratch.mp3")}"/></asset>')
assert "rCap" not in X
Y=X
for i in sorted(adds,key=lambda i:-clips[i]["end"]):
    c=clips[i]; e=c["end"]
    if c["self"]:            # <asset-clip .../> -> open it up
        tag=Y[c["pos"]:e]; Y=Y[:c["pos"]]+tag[:-2]+">"+"".join(adds[i])+"</asset-clip>"+Y[e:]
    else: Y=Y[:e]+"".join(adds[i])+Y[e:]
Y=Y.replace("</resources>",res+"</resources>",1)
open(out,"w").write(Y)
print(f"{sum(len(v) for v in adds.values())} items added to {len(adds)} of {len(clips)} clips; project {float(TOT):.2f}s")
