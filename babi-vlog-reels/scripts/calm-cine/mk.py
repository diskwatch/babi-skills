import sys,os,numpy as np
sys.path.insert(0,os.path.expanduser('~/Movies/NY Blob Reel Dec 24/work'));from mklut import inv,M,rec
def cube(name,ex,wb=(1,1,1),sat=1.15,con=1.0,toe=.02):
    n=33;g=np.linspace(0,1,n);b,gg,r=np.meshgrid(g,g,g,indexing='ij');x=np.stack([r.ravel(),gg.ravel(),b.ravel()],1)
    lin=np.maximum((inv(x)@M.T)*np.array(wb),0)*ex; m=lin.max(1,keepdims=True)+1e-6
    tl=lambda v:np.where(v<.35,v,.35+.75*np.tanh((v-.35)/2.2)); y=.5*tl(lin)+.5*lin/m*tl(m); y=np.clip(rec(y),0,1.1)
    l=(y@np.array([.2126,.7152,.0722]))[:,None]; y=l+(y-l)*sat
    y=np.clip((y-toe)/(1-toe),0,None); y=y+con*.35*(y-.45)*np.clip(y,0,1)*np.clip(1-y,0,1)*2
    with open(f'luts/{name}.cube','w') as f: f.write(f'TITLE "{name}"\nLUT_3D_SIZE {n}\n');np.savetxt(f,np.clip(y,0,1),fmt='%.5f')
for a in ([('Syrniki',2.1,(.95,1.05,1.02),1.0,1.1,.03),('SF day',1.15,(1.02,1.0,.97),1.12,1.4,.05),('SF hall',1.6,(1.0,1.0,.98),1.2,1.2,.03),('SF grey',1.55,(1.03,1.0,.98),1.35,1.8,.07),
 ('Uni class',1.7,(1.04,1.0,.95),1.15,1.3,.04),('Uni dark',2.6,(1.03,1.0,.97),1.12,1.3,.05),('Uni night',2.4,(1.0,1.0,1.04),1.2,1.5,.05),('Uni snow',1.35,(1.0,1.0,1.03),1.12,1.4,.05),
 ('Mtn day',1.25,(1.03,1.0,.95),1.16,1.2,.04),('Mtn dusk',1.7,(1.04,1.0,.97),1.25,1.3,.04)]): cube(*a)
