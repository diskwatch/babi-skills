# vl.py: voice-line library. key -> (source, isolate?, pieces). regions -> demucs -> tightened wav in vl/
import subprocess,os,wave,json,sys,numpy as np
IG='/private/tmp/claude-501/s/621137869436/scratchpad/q/ig/%s.m4a';SR=48000
mem={os.path.basename(p).replace('New Recording ','').replace('.m4a',''):p for p,r in json.load(open('memos/memos.json')).items() if r['seg']}
S=json.load(open('vl.json'));os.makedirs('vl/raw',exist_ok=True)
def rd(p,a=0,d=None):
    c=['ffmpeg','-v','quiet','-ss',f'{a:.3f}']+(['-t',f'{d:.3f}'] if d else [])+['-i',p,'-map','0:a:0','-ac','1','-ar',str(SR),'-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).copy()
def wr(o,y): w=wave.open(o,'w');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.repeat(np.clip(y,-1,1)[:,None],2,1)*32767).astype(np.int16).tobytes());w.close()
src=lambda s:mem[s[4:]] if s.startswith('memo') else IG%s
todo=[]
for k,(s,P) in S.items():
    a=max(0,P[0][0]-1.5);b=P[-1][1]+1.5
    o=f'vl/raw/{k}.wav';y=rd(src(s),a,b-a);old=os.path.exists(o) and os.path.getsize(o)
    wr(o,y)
    if not s.startswith('memo') and (old!=os.path.getsize(o) or not os.path.exists(f'vl/dm/htdemucs/{k}/vocals.wav')): todo.append(o)
if todo: subprocess.run([os.path.expanduser('~/.claude/song-venv/bin/python'),'-m','demucs','--two-stems','vocals','-d','mps','-o','vl/dm']+todo,check=True,capture_output=True)
for k,(s,P) in S.items():
    off=max(0,P[0][0]-1.5);x=rd(f'vl/raw/{k}.wav' if s.startswith('memo') else f'vl/dm/htdemucs/{k}/vocals.wav');out=[]
    pk=np.abs(x).max();x=x*min(4,.55/pk) if pk<.55 else x
    for n,(a,b) in enumerate(P):
        y=x[int((a-off)*SR):int((b-off)*SR)].copy();h=int(.02*SR);r=np.array([20*np.log10(np.sqrt((y[i:i+h]**2).mean())+1e-6) for i in range(0,len(y)-h,h)]);q=r<max(-42,np.percentile(r,90)-27);i=0;keep=[];st=0
        while i<len(q):
            if q[i]:
                j=i
                while j<len(q) and q[j]: j+=1
                g=(j-i)*.02
                if i==0: st=max(0,j*h-int(.08*SR))
                elif j>=len(q): keep.append((st,min(len(y),i*h+int(.14*SR))));st=None
                elif g>.42: keep.append((st,i*h+int(.17*SR)));st=j*h-int(.13*SR)
                i=j
            else: i+=1
        if st is not None: keep.append((st,len(y)))
        for u,v in keep: z=y[u:v].copy();f=int(.012*SR);z[:f]*=np.linspace(0,1,f);z[-f:]*=np.linspace(1,0,f);out.append(z)
        if n<len(P)-1: out.append(np.zeros(int(.14*SR),np.float32))
    y=np.concatenate(out);wr(f'vl/{k}.wav',y);print(k,round(len(y)/SR,1),flush=True)
