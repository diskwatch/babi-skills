import numpy as np
# S-Log3 / S-Gamut3.Cine -> Rec.709 display (gamma 2.4-ish curve w/ soft shoulder)
def inv(x):
    x=np.asarray(x,float);c=x*1023
    return np.where(c>=171.2102946929,(10**((c-420)/261.5))*(0.18+0.01)-0.01,(c-95)*0.01125/(171.2102946929-95))
M=np.array([[1.6269474,-0.5401385,-0.0868089],[-0.1785155,1.4179409,-0.2394254],[-0.0444361,-0.1959199,1.2403560]])
def tone(l,exp=1.0):
    l=np.maximum(l,0)*exp
    # filmic-ish: linear toe, soft shoulder
    a=l*(1+l/16.0)/(1+l); a=a/ (1*(1+1/16.0)/2)*0.62
    return np.clip(a,0,1.2)
def rec(l):
    return np.where(l<0.018,4.5*l,1.099*np.power(np.maximum(l,1e-9),0.45)-0.099)
def base(rgb,exp=1.0):
    lin=inv(rgb)@M.T
    return np.clip(rec(tone(lin,exp)),0,1)
if __name__=='__main__':
    import sys
    n=33;g=np.linspace(0,1,n);b,gg,r=np.meshgrid(g,g,g,indexing='ij')
    x=np.stack([r.ravel(),gg.ravel(),b.ravel()],1);y=base(x,float(sys.argv[2]) if len(sys.argv)>2 else 1.0)
    with open(sys.argv[1],'w') as f:
        f.write(f'LUT_3D_SIZE {n}\n');[f.write('%.6f %.6f %.6f\n'%tuple(v)) for v in y]
