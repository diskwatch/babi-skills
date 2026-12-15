"""Caption every person in Babi's exported grad-year projects (Dec 15 2026).
Same look as the V2 captions (Avenir Next Condensed Heavy, white + black stroke, year in pink, Position 0 -216),
a little smaller (CAP_SIZE). Existing titles are replaced so both projects match.
usage: python caption_export.py <Info.fcpxml> <capwords.json> <out.fcpxml>"""
import sys, json, re, xml.etree.ElementTree as ET
from fractions import Fraction as F

CAP_SIZE = 64          # V2 was 78
WHITE, PINK = "1 1 1 1", "0.93 0.24 0.87 1"
YEARS = dict(Rick="2005", Allie="2014", Andrew="2003", Marcus="2020", Bex="1999", Jake="2014", Babi="2022", Adam="2004",
             Jess="2012", Rashid="2008", Lady2013="2013", Tyler="2009", RedShirt="2014", Stu="1998")
NAMECALL = dict(Rick="YO RICK", Bex="BEX", Marcus="MARCUS")
src, wj, out = sys.argv[1:4]
words = json.load(open(wj))
t = lambda x: F(x.rstrip("s")) if x else F(0)
def r(x):
    x = F(round(F(x) * 30), 30); return f"{x.numerator}/{x.denominator}s" if x.denominator != 1 else f"{x.numerator}s"

tree = ET.parse(src); root = tree.getroot(); TS = [0]

def chunks(person, ws, is_answer):
    """[(text, t0, colour)] for one talk piece"""
    low = [w[0].lower().strip(",.?!") for w in ws]
    res = []
    if is_answer or not any(x in low for x in ("graduate", "school")):
        t0 = ws[0][1] if ws else None
        return [(YEARS[person], t0, PINK)]
    i = 0
    if low and low[0] not in ("when", "what", "did", "year"):          # name call
        res.append((NAMECALL.get(person, low[0].upper()), ws[0][1], WHITE)); i = 1
    # question: first word may be clipped at the cut -> still caption the full phrase from the cut
    j = low.index("graduate") if "graduate" in low else len(low)
    lead = "WHAT YEAR DID YOU" if "year" in low[i:j] or person in ("Stu", "Tyler", "Adam", "Marcus") else "WHEN DID YOU"
    res.append((lead, ws[i][1] if i < len(ws) else None, WHITE))
    if "graduate" in low: res.append(("GRADUATE", ws[low.index("graduate")][1], WHITE))
    if "high" in low: res.append(("HIGH SCHOOL?", ws[low.index("high")][1], WHITE))
    rest = [k for k in range(len(low)) if k > max(low.index("school") if "school" in low else -1, j)]
    yr = [k for k in rest if re.search(r"\d|nine|five|four|oh", low[k])]
    if yr: res.append((YEARS[person], ws[yr[0]][1], PINK))
    return res

def title(tid, off, dur, text, col):
    TS[0] += 1; ts = f"gcap{TS[0]}"
    x = (f'<title ref="r4" lane="1" offset="{r(off)}" name="Caption - {text}" start="3600s" duration="{r(dur)}">'
         f'<param name="Position" key="9999/999166631/999166633/1/100/101" value="0 -216"/>'
         f'<param name="Flatten" key="9999/999166631/999166633/2/351" value="1"/>'
         f'<param name="Alignment" key="9999/999166631/999166633/2/354/999169573/401" value="1 (Center)"/>'
         f'<text><text-style ref="{ts}">{text}</text-style></text><text-style-def id="{ts}">'
         f'<text-style font="Avenir Next Condensed" fontSize="{CAP_SIZE}" fontFace="Heavy" fontColor="{col}" bold="1" strokeColor="0 0 0 1" '
         f'strokeWidth="-3" shadowColor="0 0 0 0.6" shadowOffset="3 315" shadowBlurRadius="6" alignment="center"/></text-style-def></title>')
    return ET.fromstring(x)

report = {}
for p in root.iter("project"):
    rows = words[p.get("name")]; spine = p.find("sequence/spine"); report[p.get("name")] = []
    talk = [c for c in spine if c.tag == "asset-clip" and "(freeze)" not in c.get("name", "")]
    assert len(talk) == len(rows)
    for c in spine:                                   # drop old captions
        for k in list(c):
            if k.tag == "title": c.remove(k)
    seen_q = {}
    for c, row in zip(talk, rows):
        person = c.get("name").split()[1]
        off, st, du = t(c.get("offset")), t(c.get("start")), t(c.get("duration"))
        is_ans = seen_q.get(person, False)
        ch = chunks(person, row["words"], is_ans)
        if any(x[0] in ("GRADUATE", "HIGH SCHOOL?") for x in ch): seen_q[person] = True
        ch = [(txt, max(F(t0).limit_denominator(1000) - F(1, 20), off) if t0 is not None else off + F(1, 10), col) for txt, t0, col in ch]
        ch[0] = (ch[0][0], off if ch[0][1] - off < F(1, 3) else ch[0][1], ch[0][2])
        for i, (txt, t0, col) in enumerate(ch):
            t1 = ch[i + 1][1] if i + 1 < len(ch) else off + du
            t0, t1 = F(round(t0 * 30), 30), F(round(t1 * 30), 30)
            if t1 - t0 < F(4, 30): continue
            el = title(0, st + (t0 - off), t1 - t0, txt, col)
            # anchored items go after timeMap/adjust-* and before markers
            idx = len([k for k in c if k.tag in ("conform-rate", "timeMap") or k.tag.startswith("adjust-") or k.tag in ("audio-channel-source",)])
            c.insert(len(list(c)), el) if not any(k.tag == "marker" for k in c) else c.insert(idx, el)
            report[p.get("name")].append((round(float(t0), 2), round(float(t1), 2), txt))
s = ET.tostring(root, encoding="unicode")
open(out, "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n\n' + s)
for k, v in report.items():
    print("==", k)
    for x in v: print("  ", x)
