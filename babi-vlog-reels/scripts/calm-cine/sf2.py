from eng import *;import shutil
T='San Francisco Calm Edit V2';D,_=dirs('San Francisco Calm Edit');XD=_;M='/Volumes/Extreme SSD/S26/FX30 Media/CALIFORNIA/May/INTRO TO CALI/';G=M+'May 14 Golden Gate Bridge +/';Y=M+'May 16 /';A='/Volumes/Extreme SSD/S26/FX30 Media/CALIFORNIA/August/'
B=.4181;SONG=glob.glob("/Volumes/Babi's 2TB/Songs/CINEMATIC /men i trust*")[0];END=18.0;TL=fr(11.0)
body=[(G,'C3842',1.0,6,'SF day'),(A,'C4263',9.5,4,'SF grey'),(Y,'C3853',.6,4,'SF day'),(Y,'C3852',1.0,4,'SF hall'),(Y,'C3854',2.0,4,'SF hall'),(Y,'C3861',6.2,4,'709'),(Y,'C3863',1.2,4,'709'),(Y,'C3907',.8,4,'709'),(Y,'C3895',1.95,4,'709'),(Y,'C3866',4.0,4,'709'),(Y,'C3888',.8,4,'709'),(Y,'C3889',2.0,6,'709'),(Y,'C3891',1.2,4,'709'),(Y,'C3897',8.0,4,'709'),(Y,'C3896',1.6,4,'709'),(Y,'C3899',.6,4,'709'),(G,'C3841',25.6,6,'709'),(Y,'C3892',3.0,5,'709'),(G,'C3842',16.5,9,'SF day')]
S=[dict(src=G+'C3818.MP4',t=END-TL/FPS,n=TL,g='709')];b=0
for d,c,t,k,g in body: S.append(dict(src=d+c+'.MP4',t=t,n=fr((b+k)*B)-fr(b*B),g=g));b+=k
clips(S,D,'SF2');W=json.load(open('lines/words.json'));CS=('Helvetica Neue',52,0,-440)
GR=dict(job=[6,8,5,3,4,7,3],chance=[7,7,5,4,6],sign=[5,5,5,5,4,4,2],chase=[3,9,2,2,3]);NM=dict(job='A - find a job',chance='B - take that chance',sign='C - take this as your sign',chase='D - if in doubt');V=[]
for k in ('job','chance','sign','chase'):
    w=f'{D}Clips/SF2 Line {NM[k]}.wav';shutil.copy(f'lines/{k}.wav',w);ln=int(subprocess.run(['ffprobe','-v','error','-show_entries','stream=nb_samples,duration_ts','-of','csv=p=0',w],capture_output=True,text=True).stdout.split(',')[0])/48000
    tun=fr(.7+ln+1.0);t0=tun/FPS;N=tun+sum(s['n'] for s in S[1:]);TT=N/FPS
    v=dict(id='sf_'+k,name=f'San Francisco Calm Edit V2{NM[k]}',shots=[(S[0],TL-tun,tun)]+[(s,0,s['n']) for s in S[1:]],song=song(SONG,28.33-t0,TT+3,f'{D}Clips/SF2 Song {NM[k][0]}.wav'),lines=[(w,.7)],vfade=0)
    v['sk']=[(0,-60),(.5,-17),(.7+ln,-17),(t0-.1,-2),(TT-1.6,-2),(TT,-60)]
    v['titles']=capts(W[k],.7,GR[k],CS)+[('SAN FRANCISCO',t0,t0+6*B,'Herculanum',96,210,-70)];V.append(v)
if 'x' not in sys.argv:
    for v in V: render(v,XD)
xml(T,V,D,S);json.dump(V,open('sf2_v.json','w'))
