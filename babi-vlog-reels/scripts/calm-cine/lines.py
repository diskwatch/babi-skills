# lines.py: tightened voice lines from the isolated vocals -> wav + word times
import wave,json,sys,os,numpy as np
Q='/private/tmp/claude-501/s/621137869436/scratchpad/q/'
import subprocess
OFF=dict(job=104,sign=46,chance=18,chase=60,sunset=5)
P=dict(job=[(110.0,119.53)],sign=[(49.32,52.96),(60.31,63.8)],chance=[(22.16,27.79)],chase=[(66.70,68.42),(70.24,73.2)],sunset=[(33.12,39.66)])
SR=48000;os.makedirs('lines',exist_ok=True)
for k,L in P.items():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f'{Q}dm/htdemucs/{k}/vocals.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    out=[]
    for a,b in L:
        y=x[int((a-OFF[k])*SR):int((b-OFF[k])*SR)].copy();h=int(.02*SR)
        r=np.array([20*np.log10(np.sqrt((y[i:i+h]**2).mean())+1e-6) for i in range(0,len(y)-h,h)]);q=r<-34;i=0;keep=[];s=0
        while i<len(q):
            if q[i]:
                j=i
                while j<len(q) and q[j]: j+=1
                n=(j-i)*.02
                if i==0: s=max(0,j*h-int(.08*SR))
                elif j>=len(q): keep.append((s,min(len(y),i*h+int(.12*SR))));s=None
                elif n>.34: keep.append((s,i*h+int(.12*SR)));s=j*h-int(.12*SR)
                i=j
            else: i+=1
        if s is not None: keep.append((s,len(y)))
        for u,v in keep:
            z=y[u:v].copy();f=int(.012*SR);z[:f]*=np.linspace(0,1,f);z[-f:]*=np.linspace(1,0,f);out.append(z)
        print(k,a,'pieces',[(round(a+u/SR,2),round(a+v/SR,2)) for u,v in keep])
        if len(L)>1 and (a,b)!=L[-1]: out.append(np.zeros(int(.12*SR),np.float32))
    y=np.concatenate(out);w=wave.open(f'lines/{k}.wav','w');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.repeat(np.clip(y,-1,1)[:,None],2,1)*32767).astype(np.int16).tobytes());print(k,'len',round(len(y)/SR,2))
