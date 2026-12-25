from eng import *;import shutil
T='Yosemite and the Mountains';D,XD=dirs(T);P={}
for f in ('m1.lst','m2.lst','m3.lst'):
    for l in open(f): a=l.strip().split('|');P[a[0]]=(a[1],a[2])
SRC=glob.glob("/Volumes/Babi's 2TB/Songs/CINEMATIC /clams*")[0];B=.4644
sh=[('C4103',10.2,7),('C0326',3.0,6),('C4116',116.0,7),('C4066',54.5,6),('C4122',8,4),('C0391',30,5),('C4079',7,4),('C4167',34,4),('C4108',38,4),('C4233',2.6,4),('C4205',2.5,4),('C0335',.6,4),('C4211',3.2,4),('C4215',15,4),('C4223',4,4),('C4222',8,5),('C4111',72,4),('C4129',13.2,4),('C0311',4.3,4),('C4120',5,4),('C4235',38,4),('C4178',19.6,10)]
S=[];b=0
for c,t,k in sh: S.append(dict(src=P[c][0],t=t,n=fr((b+k)*B)-fr(b*B),g=P[c][1]));b+=k
clips(S,D,'MTN');W=json.load(open('lines/words.json'))['sunset'];t0=sum(s['n'] for s in S[:3])/FPS;N=sum(s['n'] for s in S);TT=N/FPS
w=f'{D}Clips/MTN Line - last sunrise.wav';shutil.copy('lines/sunset.wav',w);at=1.2
v=dict(id='mtn',name=T+' V1',shots=[(s,0,s['n']) for s in S],song=song(SRC,29.87-t0,TT+3,D+'Clips/MTN Song.wav'),lines=[(w,at)],vfade=2.0)
v['sk']=[(0,-60),(.5,-11),(at+5.6,-11),(t0-.5,-3),(t0-.06,-3),(t0,-7),(TT-2.6,-7),(TT,-60)];v['titles']=capts(W,at,[5,5,3,2,7],('Helvetica Neue',52,0,-440))+[('YOSEMITE',t0,t0+S[3]['n']/FPS,'Herculanum',110,-420,330)]
render(v,XD);xml(T+' V1',[v],D,S)
