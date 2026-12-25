# stack.py sf|wl : V3/V2 timelines with every voice line stacked + disabled, each ending 1 s before the drop
from eng import *;import shutil,re
def lines(D,tag,keys,t0,pick):
    os.makedirs(D+'Voice lines',exist_ok=True);L=[]
    for n,(k,nm) in enumerate(keys):
        w=f'{D}Voice lines/{tag} {n+1:02d} {nm}.wav';shutil.copy(k,w);L.append((w,round(t0-1.0-wlen(w),4)));assert L[-1][1]>=.3,(nm,L[-1])
    return [L[pick]],[x for i,x in enumerate(L) if i!=pick],L
def K(p,names): return [(glob.glob(f'vl/{a}*.wav')[0] if not a.startswith('lines/') else a,b) for a,b in names]
if sys.argv[1]=='sf':
    src=open('sf2.py').read().split("clips(S,D,'SF2')")[0].split('import shutil\n')[1];exec(src)
    clips(S,D,'SF2');tl=fr(15.4);tun=[dict(src=G+'C3818.MP4',t=END-tl/FPS,n=tl,g='709')];clips(tun,D,'SF3');t0=tl/FPS
    keys=K('SF',[('SF07','there is no in another life'),('SF05','whats the fun in having it all figured out'),('SF09','ill never know unless i do it'),('SF08','think it do it dont look back'),('SF26','keep doing it even when people dont understand'),('SF06','not knowing and still doing it anyway'),('SF24','were all living for the first time'),('SF10','trust my gut'),('SF11','how your early 20s are supposed to go'),('SF14','embrace the hassle'),('SF15','choose your own adventure'),('SF18','in the wild where im meant to be'),('SF16','you can do whatever you want'),('SF25','pack a car and do it'),('SF13','if it feels right trust your gut'),('SF12','nobody knows the full story'),('SF20','keep moving forward'),('SF22','not stopping anytime soon'),('SF23','you dont need it all figured out'),('SF17','ruthlessly believe in myself'),('SF21','trust in yourself'),('SF27','the more you learn'),('SF19','wherever you are get outside'),('lines/job.wav','find a job'),('lines/chance.wav','take that chance'),('lines/sign.wav','take this as your sign'),('lines/chase.wav','if in doubt chase it'),('lines/sunset.wav','all things end')])
    L,A,all_=lines(D,'SF',keys,t0,0);sh=[(tun[0],0,tl)]+[(s,0,s['n']) for s in S[1:]];TT=sum(n for *_,n in sh)/FPS
    v=dict(id='sf3',name='San Francisco Calm Edit V3 - voice line stack',shots=sh,lines=L,alts=A,titles=[('SAN FRANCISCO',t0,t0+6*B,'Herculanum',96,210,-70)]);split(v,SONG,28.33,t0,TT,D,'SF3',-17,-2);ti='San Francisco Calm Edit V3';SS=[tun[0]]+S[1:]
else:
    src=open('uni.py').read().split("clips(S,D,'UNI')")[0].split('import json as J\n')[1];exec('import json as J\n'+src)
    clips(S,D,'UNI');W='/Volumes/Extreme SSD/2tb/F25/Walking to Lib Patagonina/';ex=[dict(src=W+'C0633.MP4',t=56.0,n=fr(2.6),g='709')];clips(ex,D,'UN2')
    base=[(S[ix[(c,t)]],0,n) for c,t,n in A[0]+M[0]];sh=[(ex[0],0,ex[0]['n'])]+base;t0=(ex[0]['n']+sum(n for *_,n in A[0]))/FPS;TT=sum(n for *_,n in sh)/FPS
    keys=K('W',[('L2','all the people i met'),('L1','im not a student anymore'),('W05','time at university goes too fast'),('W08','the beginning of the end'),('W10','dont take the bullshit for granted'),('W06','four years of my life'),('L5','everyone who was a part of it'),('W07','hard to put into words'),('W01','end of my fourth year'),('W02','back in the hometown full version'),('W03','now its just me against me'),('W11','how close you are with people'),('W12','people you havent met yet'),('W16','strangers became family'),('W17','dark mornings freezing mornings'),('W13','how far youve come'),('W14','that version of you'),('W15','what four years taught me'),('W21','life changes every couple months'),('W20','if you have a story you can tell'),('W19','well this is it folks'),('SF20','keep moving forward'),('SF24','were all living for the first time')])
    L,A2,all_=lines(D,'WL',keys,t0,0);M0=M[0][0][2]
    v=dict(id='wl2',name='Waterloo University Montage V2 - voice line stack',shots=sh,lines=L,alts=A2,titles=[('WATERLOO',t0,t0+M0/FPS,'Herculanum',130,130,340)],vfade=1.2);split(v,SRC,12.79,t0,TT,D,'UN2',-13,-6.5,1.8);ti='Waterloo University Montage V2';SS=ex+S
print(ti,'intro',round(t0,2),'lines',len(all_),flush=True);xml(ti,[v],D,SS);render(v,XD);json.dump([(os.path.basename(w)[:-4],a,round(wlen(w),1)) for w,a in all_],open(f'stack_{sys.argv[1]}.json','w'))
