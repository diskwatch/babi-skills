# eng.py: shots -> graded ProRes clips on the 2TB, mp4 per version, one FCPXML with a project per version
import json,subprocess,os,glob,sys,concurrent.futures as cf
from urllib.parse import quote
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FPS=24000/1001;HD=12;F=lambda n:f'{n*1001}/24000s' if n else '0s';fr=lambda t:round(t*FPS)
R="/Volumes/Babi's 2TB/Babiontherun/Fall26/";DL=os.path.expanduser('~/Downloads/');X709=",curves=all='0/0 0.25/0.22 0.75/0.79 1/1',eq=saturation=1.08"
OUT=",scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,fps=24000/1001"
ENC=['-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart']
def run(c): subprocess.run(['nice','ffmpeg','-y','-v','error']+c,check=True)
def esc(s): return s.replace('&','&amp;').replace('"','&quot;').replace('<','&lt;')
def dirs(T):
    a=f'{R}XML/Dec 24 {T}/';b=f'{R}Exports/Vlogs/Dec 24 {T}/';os.makedirs(a+'Clips',exist_ok=True);os.makedirs(b,exist_ok=True);return a,b
def mkclip(s,D,pre,j):
    # s: src,t,n,g(log lut name or '709'),opt zoom,slow
    log=s['g']!='709';o=f"{D}Clips/{pre} {j+1:02d} {os.path.basename(s['src'])[:-4]}.mov";N=s['n']+2*HD;ss=max(0,s['t']-HD/FPS)
    s.update(f=o,name=f"{pre} {j+1:02d} {os.path.basename(s['src'])[:-4]}",head=fr(s['t']-ss),total=N)
    k=json.dumps([s['src'],s['t'],s['n'],s['g'],s.get('vf','')]);m=o+'.key'
    if os.path.exists(o) and os.path.exists('keys/'+s['name']) and open('keys/'+s['name']).read()==k: return
    vf='scale=1920:1080:flags=lanczos:in_color_matrix=bt709:in_range='+('pc' if log else 'tv')+',format=gbrp10le'+(f",lut3d='luts/{s['g']}.cube'" if log else X709)+s.get('vf','')+OUT
    run(['-ss',f'{ss:.5f}','-i',s['src'],'-map','0:v:0','-vf',vf,'-frames:v',str(N),'-an','-c:v','prores_ks','-profile:v','2','-vendor','apl0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',o])
    os.makedirs('keys',exist_ok=True);open('keys/'+s['name'],'w').write(k)
def clips(S,D,pre):
    with cf.ThreadPoolExecutor(2) as e: list(e.map(lambda a:mkclip(a[1],D,pre,a[0]),enumerate(S)))
    for s in S:
        s['total']=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',s['f']],capture_output=True,text=True).stdout.strip(',\n '));assert s['total']>=s['head']+s['n'],(s['name'],s['total'],s['head'],s['n'])
FT={'Helvetica Neue':('/System/Library/Fonts/HelveticaNeue.ttc',1),'Herculanum':('/System/Library/Fonts/Supplemental/Herculanum.ttf',0)}
def png(o,t,font,size,x,y):
    f,i=FT[font];f=ImageFont.truetype(f,size,index=i);im=Image.new('RGBA',(1920,1080),(0,0,0,0));p=(960+x,540-y-size*.33);s=im.copy();ImageDraw.Draw(s).text((p[0]+2,p[1]+3),t,font=f,fill=(0,0,0,200),anchor='mm')
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(5)));ImageDraw.Draw(im).text(p,t,font=f,fill='white',anchor='mm');im.save(o)
def expr(K):
    e=f'{K[-1][1]}'
    for (a,u),(b,v) in list(zip(K,K[1:]))[::-1]: e=f'if(lt(t,{b:.3f}),{u}+(t-{a:.3f})/{max(b-a,.001):.3f}*({v}-({u})),{e})'
    return f"volume='pow(10,({e})/20)':eval=frame"
def render(v,XD):
    # v: name,shots[(shot,startoffset,n)],song(wav),sk keyframes,lines[(wav,at)],titles[(t,a,b,font,size,x,y)]
    L=v['shots'];N=sum(n for _,_,n in L);T=N/FPS;inp=[];fc=''
    for i,(s,o,n) in enumerate(L): inp+=['-i',s['f']];fc+=f"[{i}:v]trim=start_frame={s['head']+o}:end_frame={s['head']+o+n},setpts=PTS-STARTPTS,setsar=1[p{i}];"
    k=len(L);fc+=''.join(f'[p{i}]' for i in range(k))+f'concat=n={k}:v=1:a=0[v0];';q=0
    for t,a,b,font,size,x,y in v['titles']:
        o=f"png/{v['id']}_{q}.png";os.makedirs('png',exist_ok=True);png(o,t,font,size,x,y);inp+=['-i',o];fc+=f"[v{q}][{k}:v]overlay=enable='between(t,{a:.3f},{b-.01:.3f})'[v{q+1}];";q+=1;k+=1
    fo=v.get('vfade');fc+=f"[v{q}]"+(f"fade=t=out:st={T-fo:.3f}:d={fo}" if fo else 'null')+'[v];';A=[]
    inp+=['-i',v['song']];fc+=f"[{k}:a]atrim=0:{T:.4f},{expr(v['sk'])}[s];";A.append('[s]');k+=1
    for j,(w,at) in enumerate(v['lines']): inp+=['-i',w];d=round(at*1000);fc+=f'[{k}:a]adelay={d}|{d}[l{j}];';A.append(f'[l{j}]');k+=1
    fc+=''.join(A)+f'amix=inputs={len(A)}:normalize=0:duration=longest,alimiter=limit=0.84:level=0[a]'
    run(inp+['-filter_complex',fc,'-map','[v]','-map','[a]','-frames:v',str(N),'-t',f'{T:.4f}']+ENC+[f"{XD}{v['name']}.mp4"]);print(v['name'],N,round(T,2),flush=True)
def xml(T,V,D,S):
    from wave import open as wo
    wl=lambda f:int(wo(f).getnframes()/48000*FPS);ids={};res=['<effect id="eT" name="Basic Title" uid=".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"/>'];ev=[]
    for i,s in enumerate(S):
        ids[s['f']]=f's{i}';res.append(f'<asset id="s{i}" name="{esc(s["name"])}" start="0s" duration="{F(s["total"])}" hasVideo="1" format="r1" videoSources="1"><media-rep kind="original-media" src="file://{quote(s["f"])}"/></asset>');ev.append(f'<asset-clip ref="s{i}" name="{esc(s["name"])}" start="0s" duration="{F(s["total"])}" format="r1" tcFormat="NDF"/>')
    au={}
    for v in V:
        for f,ro in [(v['song'],'music')]+[(w,'dialogue') for w,_ in v['lines']]:
            if f not in au: au[f]=(f'a{len(au)}',ro,wl(f),esc(os.path.basename(f)[:-4]));i,_,n,nm=au[f];res.append(f'<asset id="{i}" name="{nm}" start="0s" duration="{F(n)}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="file://{quote(f)}"/></asset>');ev.append(f'<asset-clip ref="{i}" name="{nm}" start="0s" duration="{F(n)}" tcFormat="NDF" audioRole="{ro}"/>')
    P='';tn=0
    for v in V:
        L=v['shots'];N=sum(n for _,_,n in L);sp='';o=0
        for i,(s,off,n) in enumerate(L):
            H=s['head']+off;loc=lambda t:F(H+fr(t)-o);inner=''
            if i==0:
                a,_,sn,nm=au[v['song']];K=''.join(f'<keyframe time="{F(fr(t))}" value="{d}dB"/>' for t,d in v['sk']);inner+=f'<asset-clip ref="{a}" lane="-2" name="{nm}" offset="{F(H)}" start="0s" duration="{F(min(N,sn))}" tcFormat="NDF" audioRole="music"><adjust-volume><param name="amount"><keyframeAnimation>{K}</keyframeAnimation></param></adjust-volume></asset-clip>'
            for w,at in v['lines']:
                if o<=fr(at)<o+n: a,_,ln,nm=au[w];inner+=f'<asset-clip ref="{a}" lane="-1" name="{nm}" offset="{loc(at)}" start="0s" duration="{F(ln)}" tcFormat="NDF" audioRole="dialogue"/>'
            for t,a,b,font,size,x,y in v['titles']:
                if o<=fr(a)<o+n:
                    tn+=1;inner+=f'<title ref="eT" lane="2" offset="{loc(a)}" name="{esc(t)}" start="3600s" duration="{F(fr(b)-fr(a))}"><param name="Position" key="9999/999166631/999166633/1/100/101" value="{x} {y}"/><param name="Flatten" key="9999/999166631/999166633/2/351" value="1"/><param name="Alignment" key="9999/999166631/999166633/2/354/999169573/401" value="1 (Center)"/><text><text-style ref="ts{tn}">{esc(t)}</text-style></text><text-style-def id="ts{tn}"><text-style font="{font}" fontSize="{size}" fontFace="{"Regular" if font=="Herculanum" else "Bold"}" fontColor="1 1 1 1" shadowColor="0 0 0 0.75" shadowOffset="4 315" shadowBlurRadius="8" alignment="center"/></text-style-def></title>'
            sp+=f'<asset-clip ref="{ids[s["f"]]}" name="{esc(s["name"])}" offset="{F(o)}" start="{F(H)}" duration="{F(n)}" format="r1" tcFormat="NDF">{inner}</asset-clip>\n';o+=n
        P+=f'<project name="{esc(v["name"])}"><sequence format="r1" duration="{F(N)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>{sp}</spine></sequence></project>\n'
    x='<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n<fcpxml version="1.11"><resources><format id="r1" name="FFVideoFormatRateUndefined" frameDuration="1001/24000s" width="1920" height="1080" colorSpace="1-1-1 (Rec. 709)"/>'+'\n'.join(res)+f'</resources>\n<library><event name="{esc(T)}">'+'\n'.join(ev)+P+'</event></library></fcpxml>'
    for o in(DL,D): open(f'{o}{T}.fcpxml','w').write(x)
    print('xml',subprocess.run(['xmllint','--noout','--dtdvalid','f.dtd',f'{DL}{T}.fcpxml'],capture_output=True,text=True).stderr[:300] or 'valid')
def song(src,ss,T,o): run(['-ss',f'{ss:.4f}','-t',f'{T:.4f}','-i',src,'-ac','2','-ar','48000','-c:a','pcm_s16le',o]);return o
def capts(words,at,groups,style):
    out=[];i=0
    for g in groups:
        w=words[i:i+g];i+=g;out.append([' '.join(x[0] for x in w).lower().replace('.','').replace(',','').replace('?',''),at+w[0][1],at+w[-1][2]+.12])
    assert i==len(words),(i,len(words))
    for a,b in zip(out,out[1:]):
        if a[2]>b[1] or b[1]-a[2]<.25: a[2]=b[1]
    return [(t,a,b)+style for t,a,b in out]
