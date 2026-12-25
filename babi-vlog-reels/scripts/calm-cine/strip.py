# strip.py <out> <n> <spec..> spec = name|path|lut|a|b : 10 seeks per clip, graded, times printed
import sys,subprocess,io,concurrent.futures as cf
from PIL import Image,ImageDraw
out=sys.argv[1];J=[a.split('|') for a in open(sys.argv[2]).read().split('\n') if a.strip()];K=10;W=230;H=130
def one(a):
    j,i=a;n,p,g,x,y=J[j];x,y=float(x),float(y);t=x+(y-x)*i/(K-1);log=not g.endswith('709')
    vf='scale=460:-2:in_color_matrix=bt709:in_range='+('pc' if log else 'tv')+',format=gbrp'+(f",lut3d='luts/{g}.cube'" if g!='709' else '')+',scale=230:-2,format=rgb24'
    b=subprocess.run(['nice','ffmpeg','-v','quiet','-ss',f'{t:.2f}','-i',p,'-frames:v','1','-vf',vf,'-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
    return j,i,t,(Image.open(io.BytesIO(b)) if b else None)
im=Image.new('RGB',(K*W,len(J)*(H+14)));d=ImageDraw.Draw(im)
with cf.ThreadPoolExecutor(3) as e:
    for j,i,t,f in e.map(one,[(j,i) for j in range(len(J)) for i in range(K)]):
        if f: im.paste(f,(i*W,j*(H+14)+13))
        d.text((i*W+2,j*(H+14)+1),(J[j][0]+' ' if i==0 else '')+f'{t:.1f}s',fill='yellow')
im.save(out,quality=85)
