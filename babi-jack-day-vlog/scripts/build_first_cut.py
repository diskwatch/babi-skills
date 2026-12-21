"""Birthday vlog in the @jacksdayinthelife format. usage: build_jack.py <event_dir> <tmp_dir> <venv-site ok> 
Reel time t = song time t + 4.105 (his exact offset). Cuts sit on the song's beats (reel seconds below)."""
import json,os,subprocess,sys,html
from fractions import Fraction as F
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
EV,TMP=sys.argv[1:3]; NAME="Birthday 22K Jack Style V1"; SR=48000; OFF=4.105
SONG=EV+"/Sound/Lil Uzi Vert - What You Saying.mp3"
H="My birthday as a happy\n22 year old in Montreal"
N=-14   # natural sound under the music; 0 = a spoken line
# (reel start, clip, source in, level dB, caption (kept until the next one; "" clears))
S=[(0,4457,4.20,0,H),
(3.95,4450,4.15,-6,"1:17 pm\nDrip check"),(5.46,4451,26.30,-8,"1:17 pm\nSuit up"),(6.44,4451,60.85,-8,None),(7.37,4452,18.40,-8,None),
(8.27,4454,24.30,-8,"1:35 pm\nNo gels so bagel"),(9.66,4454,75.30,-8,None),(10.64,4461,0.30,0,"1:46 pm\nRoute by Kat"),
(14.10,4460,0.00,N,"1:46 pm\nWe're off"),(14.59,4462,3.80,0,None),(16.98,4463,2.90,N,"1:51 pm\nForced rest"),
(18.05,4464,6.00,N,"1:56 pm\nParkour"),(18.51,4464,8.20,-4,None),(19.42,4465,2.20,N,"1:59 pm\nCasual church"),
(20.35,4466,4.10,0,"2:05 pm\nBonjour"),(21.25,4466,7.70,-6,None),(22.13,4467,5.30,N,"2:10 pm\nAlbino squirrel"),(23.50,4467,8.30,0,None),
(24.85,4470,5.60,N,"2:17 pm\nNew friend"),(26.64,4471,11.00,N,"2:21 pm\nFancy"),(27.57,4474,1.30,0,"2:26 pm\nOld Port"),
(30.68,4475,6.30,N,"2:27 pm\nTourist mode"),(31.63,4478,7.30,N,None),(32.54,4479,0.42,0,None),(33.42,4479,5.30,N,None),
(34.79,4480,12.40,-8,"2:36 pm\nBagel gel"),(36.60,4480,17.50,-8,None),(37.95,4482,1.40,0,"2:57 pm\nHalfway"),(40.64,4481,2.85,N,None),
(41.55,4487,2.60,0,"3:01 pm\nMount Royal"),(42.94,4487,8.20,0,None),(44.26,4488,12.90,N,"3:03 pm\nStill climbing"),
(46.07,4494,7.00,-96,"3:09 pm\nWorth it"),(47.42,4494,10.30,-96,None),(48.33,4506,12.00,-96,"3:10 pm\n1970 camera guy"),
(49.67,4507,7.10,N,"3:12 pm\nAll downhill"),(50.58,4508,3.90,N,None),(51.48,4509,0.30,N,"3:28 pm\nStairs"),
(52.39,4516,7.25,0,"3:38 pm\nHigh five?"),(54.64,4517,1.40,0,"3:39 pm\nIt's okay"),(58.22,4521,1.50,-6,"4:03 pm\n22 km. Done."),
(60.49,4522,0.45,0,""),(84.29,4528,22.60,0,"4:24 pm\nDinner time"),(87.39,None,0,0,None)]
# music level (reel s, dB): loud in the montage, ducked under spoken lines, out as the message starts
M=[(0,-13),(13.0,-13),(14.05,-2),(14.75,-2),(14.95,-10),(16.8,-10),(17.0,-2),(20.25,-2),(20.4,-8),(21.1,-8),(21.3,-2),(23.4,-2),(23.6,-10),(24.6,-10),(24.85,-2),
(27.5,-2),(27.7,-8),(30.5,-8),(30.7,-2),(32.45,-2),(32.6,-10),(33.7,-10),(33.9,-2),(37.85,-2),(38.05,-12),(40.5,-12),(40.7,-2),(41.5,-2),(41.7,-8),(44.1,-8),(44.3,-2),
(52.3,-2),(52.6,-9),(54.5,-9),(54.7,-5),(55.6,-9),(58.0,-9),(58.25,-2),(60.3,-2),(61.1,-60)]
fr=lambda x:int(round(x*30))
files=json.load(open(EV+"/_pipeline/state.json"))["files"]
P=[]; cap=""
for a,b in zip(S,S[1:]):
    if a[4] is not None: cap=a[4]
    f=files[f"IMG_{a[1]}.MOV"]; n=fr(b[0])-fr(a[0])
    assert n>=8,(a,"under 0.26 s"); assert a[2]+n/30<=f["dur"]+1e-3,(a,"past the clip end",f["dur"])
    P.append(dict(f0=fr(a[0]),n=n,clip=a[1],src=a[2],g=a[3],cap=cap,file=f))
TOT=fr(S[-1][0]); r=lambda x:(lambda q:f"{q.numerator}/{q.denominator}s" if q.denominator>1 else f"{q.numerator}s")(F(x))
# ---- caption pictures (1080x1920): his look = white, two centred lines, soft shadow
font=ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc",50,index=10)
def capimg(text,i):
    y=1420 if text==H else 1375
    im=Image.new("RGBA",(1080,1920),(0,0,0,0)); sh=Image.new("RGBA",im.size,(0,0,0,0))
    for d,c,o in((ImageDraw.Draw(sh),(0,0,0,255),3),(ImageDraw.Draw(im),(255,255,255,255),0)):
        for k,l in enumerate(text.split("\n")): d.text((540+o,y+(k-.5)*62+o),l,font=font,fill=c,anchor="mm")
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)),im).save(f"{TMP}/cap{i}.png"); return f"{TMP}/cap{i}.png"
caps={t:capimg(t,i) for i,t in enumerate(dict.fromkeys(p["cap"] for p in P if p["cap"]))}
def shot(k):
    p=P[k]; o=f"{TMP}/s{k:02d}.mp4"
    cmd=["ffmpeg","-nostdin","-v","error","-y","-threads","2","-ss",f"{p['src']:.4f}","-i",p["file"]["dest"]]
    vf="[0:v:0]fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p10le[a]"
    if p["cap"]: cmd+=["-i",caps[p["cap"]]]; vf+=";[a][1:v]overlay=format=yuv420p10,format=p010le[v]"
    else: vf+=";[a]format=p010le[v]"
    cmd+=["-filter_complex",vf,"-map","[v]","-frames:v",str(p["n"]),"-c:v","hevc_videotoolbox","-profile:v","main10","-tag:v","hvc1","-b:v","7M","-g","30","-bf","0","-video_track_timescale","30000",
        "-color_primaries","bt2020","-color_trc","arib-std-b67","-colorspace","bt2020nc","-color_range","tv",o]
    subprocess.run(cmd,check=True)
    n=int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v:0","-show_entries","stream=nb_read_packets","-of","csv=p=0",o]).decode().strip().strip(","))
    assert n==p["n"],(k,p["clip"],n,p["n"])
    L=p["n"]*1600; raw=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-ss",f"{p['src']:.4f}","-t",f"{p['n']/30+.1:.4f}","-i",p["file"]["dest"],"-map",f"0:a:{p['file'].get('astream',0)}","-ac","2","-ar",str(SR),"-f","f32le","-"])
    x=np.frombuffer(raw,np.float32).reshape(-1,2)[:L]; x=np.pad(x,((0,L-len(x)),(0,0))).copy()*(0 if p["g"]<=-96 else 10**(p["g"]/20))
    w=np.linspace(0,1,1600)[:,None]; x[:1600]*=w; x[-1600:]*=w[::-1]; return x
with ThreadPoolExecutor(3) as ex: A=np.concatenate(list(ex.map(shot,range(len(P)))))
mu=np.frombuffer(subprocess.check_output(["ffmpeg","-nostdin","-v","error","-ss",str(OFF),"-t","61.2","-i",SONG,"-ac","2","-ar",str(SR),"-f","f32le","-"]),np.float32).reshape(-1,2)
g=np.interp(np.arange(len(mu))/SR,[t for t,_ in M],[d for _,d in M]); A[:len(mu)]+=mu*(10**(g/20))[:,None]
A.astype(np.float32).tofile(f"{TMP}/mix.f32")
open(f"{TMP}/list.txt","w").write("".join(f"file 's{k:02d}.mp4'\n" for k in range(len(P))))
out=f"{EV}/Ready/{NAME}.mp4"
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","concat","-safe","0","-i",f"{TMP}/list.txt","-f","f32le","-ar",str(SR),"-ac","2","-i",f"{TMP}/mix.f32","-map","0:v","-map","1:a","-c:v","copy","-tag:v","hvc1","-af","alimiter=limit=0.89:level=false","-c:a","aac","-b:a","192k","-movflags","+faststart",out],check=True)
# ---- Final Cut XML: every clip of the shoot in the event, then the project
fm={}; res=['<format id="r0" name="FFVideoFormat1080x1920p30" frameDuration="100/3000s" width="1080" height="1920" colorSpace="1-1-1 (Rec. 709)"/>']; br=[]
aid=lambda n:"a_"+"".join(c if c.isalnum() else "_" for c in os.path.splitext(n)[0])
for n,f in sorted(files.items()):
    a,b=map(int,f["fps"].split("/")); key=(f["w"],f["h"],a,b)
    if key not in fm:
        fm[key]=f"r{len(fm)+1}"; res.append(f'<format id="{fm[key]}" frameDuration="{r(F(b,a))}" width="{f["w"]}" height="{f["h"]}" colorSpace="9-18-9 (Rec. 2020 HLG)"/>')
    d=F(int(f["dur"]*a/b),1)*F(b,a); f["_d"]=d; f["_fd"]=F(b,a); st=html.escape(os.path.splitext(n)[0])
    res.append(f'<asset id="{aid(n)}" name="{st}" start="0s" duration="{r(d)}" hasVideo="1" format="{fm[key]}" hasAudio="1" videoSources="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="file://{quote(f["dest"])}"/></asset>')
    br.append(f'<asset-clip ref="{aid(n)}" name="{st}" start="0s" duration="{r(d)}" format="{fm[key]}" tcFormat="NDF" audioRole="dialogue"/>')
res.append(f'<asset id="song" name="Lil Uzi Vert - What You Saying" start="0s" duration="{r(F(1822766,10000))}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="file://{quote(SONG)}"/></asset>')
res.append('<effect id="eT" name="Basic Title" uid=".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"/>')
sp=[]
for k,p in enumerate(P):
    f=p["file"]; s=F(round(F(p["src"]).limit_denominator(100000)/f["_fd"]))*f["_fd"]; inner=""
    if p["g"]: inner+=f'<adjust-volume amount="{p["g"]}dB"/>'
    if k==0:
        ms=F(round(OFF*SR),SR); kf="".join(f'<keyframe time="{r(ms+F(round(t*SR),SR))}" value="{d}dB"/>' for t,d in M)
        inner+=f'<asset-clip ref="song" lane="-1" offset="{r(s)}" name="Lil Uzi Vert - What You Saying" start="{r(ms)}" duration="{r(F(fr(61.2),30))}" audioRole="music"><adjust-volume><param name="amount"><keyframeAnimation>{kf}</keyframeAnimation></param></adjust-volume></asset-clip>'
    if p["cap"] and (k==0 or P[k-1]["cap"]!=p["cap"]):
        n=0
        for q in P[k:]:
            if q["cap"]!=p["cap"]: break
            n+=q["n"]
        y=-259 if p["cap"]==H else -232; t=html.escape(p["cap"],quote=False)
        inner+=(f'<title ref="eT" lane="1" offset="{r(s)}" name="{html.escape(p["cap"].replace(chr(10)," "))}" start="3600s" duration="{r(F(n,30))}"><param name="Position" key="9999/999166631/999166633/1/100/101" value="0 {y}"/>'
          f'<param name="Flatten" key="9999/999166631/999166633/2/351" value="1"/><param name="Alignment" key="9999/999166631/999166633/2/354/999169573/401" value="1 (Center)"/><text><text-style ref="ts{k}">{t}</text-style></text>'
          f'<text-style-def id="ts{k}"><text-style font="Helvetica Neue" fontSize="28" fontFace="Medium" fontColor="1 1 1 1" shadowColor="0 0 0 0.75" shadowOffset="4 315" shadowBlurRadius="8" alignment="center"/></text-style-def></title>')
    sp.append(f'<asset-clip ref="{aid(f["name"])}" name="IMG_{p["clip"]}" offset="{r(F(p["f0"],30))}" start="{r(s)}" duration="{r(F(p["n"],30))}" format="{fm[(f["w"],f["h"],*map(int,f["fps"].split("/")))]}" tcFormat="NDF" audioRole="dialogue">{inner}</asset-clip>')
X=('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n<fcpxml version="1.11">\n<resources>\n'+"\n".join(res)+'\n</resources>\n<library><event name="Dec 19 Birthday Vlog">\n'+"\n".join(br)+
 f'\n<project name="{NAME}"><sequence format="r0" duration="{r(F(TOT,30))}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>\n'+"\n".join(sp)+'\n</spine></sequence></project>\n</event></library>\n</fcpxml>\n')
open(f"{EV}/XML/{NAME}.fcpxml","w").write(X)
json.dump([dict(t=p["f0"]/30,d=p["n"]/30,clip=p["clip"],src=p["src"],cap=p["cap"]) for p in P],open(EV+"/_pipeline/decisions_jack_v1.json","w"),indent=1)
print(len(P),"shots",round(TOT/30,2),"s",out,os.path.getsize(out)//10**6,"MB")
