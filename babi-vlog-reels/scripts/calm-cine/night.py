# night.py: 45 s Waterloo at night, film look, cuts on the half-bars of Eyes Without a Face (slowed)
import long as LG
from long import *
T='Waterloo At Night';D,XD=dirs(T);U=.8565
Q=[('C2438',4.6,4),('C2438',11.4,3),('C2337',5.4,3),('C2341',.9,3),('C2346',.5,3),('C2344',5.4,2),('C2668',6.0,2),('C2658',.6,3),('C2679',1.0,3),('C2240',3.3,2),('C2238',30.6,3),('C0727',13.4,3),('C0728',12.6,2),('C0729',2.6,2),('Z2893',2.2,3),('Z2896',7.0,2),('C2661',12.4,3),('C0730',35.6,2),('C2337',.8,4)]
S=[];k=0
for n,t,b in Q: S.append(dict(src=P[n][0],t=t,n=fr((k+b)*U)-fr(k*U),g=P[n][1],vf=VF,grain=14));k+=b
clips(S,D,'NIGHT');TT=sum(s['n'] for s in S)/FPS;SRC=[x for x in glob.glob("/Volumes/Babi's 2TB/Songs/CINEMATIC /*") if 'Eyes Without' in x][0]
os.makedirs(D+'Voice lines',exist_ok=True);A=[]
for i,(a,b) in enumerate([('L3','time goes way too fast'),('L2','all the people i met'),('W08','the beginning of the end'),('W21','life changes every couple months'),('SF24','were all living for the first time'),('W13','how far youve come')]):
    w=f'{D}Voice lines/NIGHT {i+1:02d} {b}.wav';shutil.copy(glob.glob(f'vl/{a}*.wav')[0],w);A.append((w,3.5))
v=dict(id='night',name=f'{T} V1',shots=[(s,0,s['n']) for s in S],lines=[],alts=A,song=song(SRC,5.88,TT+1,f'{D}Clips/NIGHT Song.wav'),sk=[(0,-2.5),(TT-3,-2.5),(TT,-60)],vfade=1.5,titles=[('WATERLOO AT NIGHT',.3,fr(4*U)/FPS,'Herculanum',84,0,-250)])
xml(f'{T} V1',[v],D,S);render(v,XD)
