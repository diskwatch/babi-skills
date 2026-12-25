from eng import *;import json as J
T='Waterloo University Montage';D,XD=dirs(T);P={}
for f in ('ua.lst','ub.lst','uc.lst','ud.lst'):
    for l in open(f): a=l.strip().split('|');P[a[0]]=(a[1],a[2])
P['C2895']=(P['C2895'][0],'Uni class');SRC=glob.glob("/Volumes/Babi's 2TB/Songs/new/Cage The*")[0]
BT=[.49,1.04,1.56,2.07,2.58,3.09,3.62,4.16,4.67,5.18,5.74,6.29,6.8,7.31,7.85,8.38,8.89,9.4,9.94,10.47,11.01,11.52,12.05]+[float(x) for x in J.load(open('cig.json')) if x>12.3];DR=BT.index(12.59);BT[DR]=12.79
main=[('C2237',4.5,6),('C2239',.55,4),('C2339',5.0,4),('C2235',1.0,4),('C2867',100,4),('C2236',44,4),('C2494',78,4),('C2895',1.6,4),('C2896',4.7,4),('C2897',3.4,4),('C2898',.6,4),('C2901',4.8,4),('C2665',.55,4),('C2666',2.2,4),('C2404',13.4,4),('C2345',9,4),('C2407',.55,4),('C2343',2.2,4),('C2877',14.0,4),('C2884',.1,2),('C2877',21.8,7)]
def cut(L,k,z):
    O=[]
    for c,t,b in L: O.append((c,t,fr(BT[k+b]-z)-fr(BT[k]-z)));k+=b
    return O
iv=[('C2316',.5,6),('C2912',4.6,5),('C2554',36,6),('C2281',18,6)];inn=[('C2316',46,6),('C2281',18,6)];Z=[BT[0],BT[DR-12]]
A=[cut(iv,0,Z[0]),cut(inn,DR-12,Z[1])];M=[cut(main,DR,z) for z in Z];S=[];ix={}
def add(c,t,n):
    if (c,t) not in ix: ix[(c,t)]=len(S);S.append(dict(src=P[c][0],t=t,n=n,g=P[c][1]))
    S[ix[(c,t)]]['n']=max(n,S[ix[(c,t)]]['n'])
for L in A+M:
    for c,t,n in L: add(c,t,n)
for x in S:
    if 'C2867' in x['src']: x['vf']=',colorbalance=rm=-0.03:gm=-0.03:bm=0.09:bh=0.05,eq=saturation=0.92'
    if 'C2494' in x['src']: x['vf']=',colorbalance=rm=-0.05:bm=0.05,eq=saturation=0.82'
clips(S,D,'UNI');V=[];CS=('Helvetica Neue',52,0,-440)
for i,(nm,caps) in enumerate([('with voiceover space',[('i was reorganizing my files',1.0,2.9),('and i found some beautiful clips',2.9,5.1),('from my old university',5.1,7.0),('that i never posted',7.0,8.8),('so here they are',9.8,11.5)]),('no voiceover',[('clips from university i never posted',.5,5.2)])]):
    L=[(S[ix[(c,t)]],0,n) for c,t,n in A[i]+M[i]];N=sum(n for _,_,n in L);TT=N/FPS;t0=sum(n for _,_,n in A[i])/FPS
    v=dict(id=f'uni{i}',name=f'{T} V1{"AB"[i]} - {nm}',shots=L,song=song(SRC,12.79-t0,TT+3,f'{D}Clips/UNI Song {"AB"[i]}.wav'),lines=[],vfade=1.2)
    u=-12 if i==0 else -6.5;v['sk']=[(0,-60),(.4,u),(t0-.6,u),(t0-.05,-6.5),(TT-1.8,-6.5),(TT,-60)];v['titles']=[c+CS for c in caps]+[('WATERLOO',t0,t0+M[i][0][2]/FPS,'Herculanum',130,130,340)];V.append(v)
for v in V: render(v,XD)
xml(f'{T} V1',V,D,S)
