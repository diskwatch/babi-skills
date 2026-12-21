"""Babi Dec 21 12:46 export: New friend's caption position on every later time card (not Local route), + 'Start Half Marathon' card over 3.30-11.53 s."""
import re,sys
src,out=sys.argv[1:3]; x=open(src).read()
titles=list(re.finditer(r'<title [^>]*name="([^"]*)"[^>]*>.*?</title>',x,re.S))
nf=next(m for m in titles if m.group(1).startswith("2:17 pm"))
POS=re.search(r'name="Position"[^>]*value="([^"]*)"',nf.group(0)).group(1)
after=False; Y=x; changed=[]
for m in titles:
    n=m.group(1)
    if m is nf: after=True; continue
    if not after or "Local route" in n or not re.match(r"\d+:\d\d [ap]m",n): continue
    t=m.group(0); t2=re.sub(r'(name="Position"[^>]*value=")[^"]*(")',lambda q:q.group(1)+POS+q.group(2),t,count=1)
    assert t2!=t or POS in t; Y=Y.replace(t,t2,1); changed.append(n)
# new card on the IMG_4458 clip at project 3.30 s, styled exactly like New friend
clip=re.search(r'<asset-clip ref="[^"]+" offset="(\d+)/3000s" name="IMG_4458" start="([^"]+)"[^>]*>',Y)
assert clip and int(clip.group(1))==9900, clip.group(1) if clip else None
card=nf.group(0)
card=re.sub(r'lane="\d+"','lane="2"',card,count=1)
card=re.sub(r' offset="[^"]+"',f' offset="{clip.group(2)}"',card,count=1)
card=re.sub(r' start="[^"]+"',' start="3600s"',card,count=1)
card=re.sub(r' duration="[^"]+"',' duration="24700/3000s"',card,count=1)
card=re.sub(r'name="2:17 pm[^"]*"','name="1:42 pm Start Half Marathon"',card,count=1)
ids=set(re.findall(r'(?:ref|id)="(ts[^"]*)"',card))
for i in ids: card=card.replace(f'"{i}"',f'"{i}start"')
card=re.sub(r'(<text-style ref="[^"]*">)([^<]*)(</text-style>)',lambda q:q.group(1)+"1:42 pm\nStart Half Marathon"+q.group(3),card,count=1)
assert card.count("<text-style ref")==1,"multi-run text, check"
body_end=Y.index("</asset-clip>",clip.end()); body=Y[clip.end():body_end]
assert "<asset-clip" not in body and "<marker" not in body and "<filter" not in body, body[:300]   # only conform-rate / adjust-* inside
Y=Y[:body_end]+card+Y[body_end:]
open(out,"w").write(Y); print("position",POS,"applied to",changed)
