"""Frame-by-frame loudness around the end of every project in an FCPXML export.

Usage: python3 tail_probe.py Info.fcpxml
Prints one row per project:  <before the cut>|<after the cut>  one char per frame (30 fps)
  '#' > -30 dB (speech)   '+' -30..-38 dB   '.' quiet
Extend only into the '.' run after '|' (leave 2+ frames before the next '#');
if speech starts right after the cut, trim the sliver of the next word instead, or extend with a fade.
"""
import sys, subprocess, urllib.parse
import xml.etree.ElementTree as ET
from fractions import Fraction as F
import numpy as np


def t(s):
    s = s.rstrip('s')
    if '/' in s:
        n, d = s.split('/'); return F(int(n), int(d))
    return F(s)


root = ET.parse(sys.argv[1]).getroot()
A = {a.get('id'): a for a in root.iter('asset')}
for p in root.iter('project'):
    last = list(p.find('sequence/spine'))[-1]
    a = A.get(last.get('ref'))
    if a is None or a.find('media-rep') is None:
        print(f"{p.get('name')[:40]:40s} (last spine item is not a media clip)"); continue
    src = urllib.parse.unquote(a.find('media-rep').get('src')[7:])
    o = float(t(last.get('start', '0s')) + t(last.get('duration')))
    room = float(t(a.get('start', '0s')) + t(a.get('duration'))) - o
    st = max(0.0, o - 0.8)
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(st), '-t', '1.8', '-i', src,
                          '-vn', '-ac', '1', '-ar', '48000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) / 32768
    fl = 1600
    db = [20 * np.log10(np.sqrt(np.mean(x[i:i + fl] ** 2)) + 1e-9) for i in range(0, len(x) - fl, fl)]
    s = ''.join('#' if d > -30 else ('+' if d > -38 else '.') for d in db)
    k = int(round((o - st) * 30))
    print(f"{p.get('name')[:40]:40s} {s[:k]}|{s[k:]}   (source room after cut: {room:.2f}s)")
