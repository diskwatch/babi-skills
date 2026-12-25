# long.py: 2:23 nostalgic Waterloo edit. film LUT + glow + grain, cuts on Fade Into You half-bars, his own lines as narration
from eng import *;import shutil
T='Waterloo Nostalgia Long Edit';D,XD=dirs(T);P={}
for f in ('d1','d2','d3','d4','d5','d6','d7'):
    for l in open(f+'.lst'): a=l.strip().split('|');P[a[0]]=(a[1],a[2] if a[2].startswith('F ') else 'F '+a[2])
c=lambda k:.54+1.2722*k
VF=",gblur=sigma=0.7,split[a][b];[b]curves=all='0/0 0.72/0 1/1',scale=480:270,gblur=sigma=9,scale=1920:1080,colorchannelmixer=rr=1:gg=.42:bb=.16[h];[a][h]blend=all_mode=screen:all_opacity=.45,vignette=PI/6"
E_=[('C0633',53.2,4),('C0631',6.0,2),('C0642',14.6,2),('C0637',58.6,3),('C0639',23.4,2),('C0639',73.6,2),('C0640',14.5,3),
('Z2901',5.0,3),('C0641',97.5,2),('C2315',23.6,2),('C2280',48,2),('C2274',76.5,2),('C2266',40.5,2),('C2232',110,2),('R2906',4.8,2),('R2905',14.5,2),('C3429',166.5,2),('C3427',2.4,2),
('Z2891',.6,2),('Z2895',2.2,3),('Z2896',5.0,2),('C2671',.3,2),('C2344',2.4,2),('C0724',24,2),('C0727',11.0,3),('C0729',.5,2),('C2238',16.6,2),('C2240',2.4,2),('C0730',32.2,2),('C2438',10.3,2),
('C2888',24.2,3),('C2887',4.2,2),('C2892',3.2,2),('C2906',10.6,2),('C2906',30.0,2),('C2917',1.2,2),('C2921',20.5,2),('C2924',7.8,2),('C2923',22,2),
('C3502',8.6,2),('C3509',2.6,3),('C3513',10.9,2),('C3516',6.3,2),('C3505',28.6,2),
('C2314',45.8,3),('C0637',69,2),('Z2897',3.6,3),('C0633',8.2,7)]
FX={'C2280':',colorbalance=rm=.09:gm=-.02:bm=-.05:rh=.06:gh=-.02:bh=-.03','C2274':',crop=1536:864:0:70,scale=1920:1080:flags=lanczos'}
k=0;S=[];st=[]
for n,t,b in E_:
    a=0 if k==0 else c(k);z=c(k+b);st.append((k,n));S.append(dict(src=P[n][0],t=t,n=fr(z)-fr(a),g=P[n][1],vf=FX.get(n,'')+VF,grain=14));k+=b
print('units',k,'len',round(c(k),2),flush=True)
if __name__=='__main__':
    clips(S,D,'LONG')
    SRC=glob.glob("/Volumes/Babi's 2TB/Songs/**/Fade into you - Mazzy Star (slowed).mp3",recursive=True)[0];TT=sum(s['n'] for s in S)/FPS
    G=lambda a:glob.glob(f'vl/{a}*.wav')[0];os.makedirs(D+'Voice lines',exist_ok=True);u=dict(st and [(n,k) for k,n in st])
    def put(key,nm,at): w=f'{D}Voice lines/LONG {nm}.wav';shutil.copy(G(key),w);return (w,round(at,3))
    L=[put('L1','1 im not a student anymore',1.3),put('L3','2 time goes way too fast',c(23)),put('L2','3 all the people i met',c(47)),put('W16','4 strangers became family',c(68)),put('L5','5 everyone who was a part of it',c(87)),put('SF20','6 keep moving forward',c(99))]
    al=[('W08','the beginning of the end'),('W05','time goes too fast longer'),('W11','how close you are with people'),('W12','people you havent met yet'),('W10','dont take the bullshit for granted'),('W07','hard to put into words'),('W01','end of my fourth year'),('W03','now its just me against me'),('W17','dark mornings freezing mornings'),('W13','how far youve come'),('W06','four years of my life'),('W21','life changes every couple months'),('SF24','were all living for the first time'),('W19','well this is it folks')]
    A=[put(a,f'spare {i+1:02d} {b}',7.4) for i,(a,b) in enumerate(al)]
    hi,lo=-3.0,-12.0;K=[(0,-60),(.9,lo)]
    for w,a in L:
        z=a+wlen(w)
        if K[-1][1]==hi: K+=[(max(K[-1][0]+.05,a-.7),hi),(a-.05,lo)]
        K+=[(z,lo),(z+1.1,hi)]
    K+=[(TT-4.5,hi),(TT,-60)]
    v=dict(id='long',name=f'{T} V1',shots=[(s,0,s['n']) for s in S],lines=L,alts=A,song=song(SRC,0,TT+1,f'{D}Clips/LONG Song.wav'),sk=K,vfade=2.5,titles=[('WATERLOO',c(18),c(21),'Herculanum',120,-330,250)])
    xml(f'{T} V1',[v],D,S);render(v,XD);print([(os.path.basename(w)[5:],a,round(a+wlen(w),1)) for w,a in L])
