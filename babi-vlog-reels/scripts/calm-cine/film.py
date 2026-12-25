# film.py: film-look LUTs. F <name>.cube = existing look + film print; 'F 709.cube' = same on normal video
import numpy as np
def load(f): return np.array([l.split() for l in open(f) if l[:1] in '01'],float)
def film(y,sat=.86):
    y=np.clip(y,0,1);L=np.array([.2126,.7152,.0722]);l=(y@L)[:,None]
    r,g,b=y.T;gd=np.clip(g-np.maximum(r,b),0,1)            # greens -> olive
    y=np.stack([r+.45*gd,g-.18*gd,b-.10*gd],1);bd=np.clip(b-np.maximum(r,g),0,1);y=np.stack([y[:,0],y[:,1]+.28*bd,y[:,2]-.10*bd],1) # blues -> teal
    l=(y@L)[:,None];y=l+(y-l)*sat;l=np.clip(l,0,1)
    s=y+.10*np.sin(2*np.pi*(y-.5))*.55                      # soft S
    s=.052+s*(.935-.052)                                    # lifted blacks, held whites
    w=np.clip((l-.35)/.65,0,1);k=np.clip(1-l/.42,0,1)
    s=s+w*np.array([.030,.008,-.045])+k*np.array([-.010,.006,.016])+np.array([.010,.002,-.010])*(1-w)*(1-k)
    return np.clip(s,0,1)
def save(n,y):
    with open(f'luts/{n}.cube','w') as f: f.write(f'TITLE "{n}"\nLUT_3D_SIZE 33\n');np.savetxt(f,y,fmt='%.5f')
for n in ('Uni class','Uni dark','Uni night','Uni snow','SF day'): save('F '+n,film(load(f'luts/{n}.cube')))
g=np.linspace(0,1,33);b,gg,r=np.meshgrid(g,g,g,indexing='ij');save('F 709',film(np.stack([r.ravel(),gg.ravel(),b.ravel()],1)))
