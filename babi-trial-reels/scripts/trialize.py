"""Turn Babi's exported reels (FCPXML) into Instagram trial variants.

Usage: python3 trialize.py Info.fcpxml plan.json out.fcpxml

plan.json: {"<project name exactly as exported>": {
    "header": "new hook text\\nsecond line" | null,     # null = leave the header as is
    "dx": 0, "dy": -9,          # caption Position nudge (Basic Title units), every non-header title
    "end_frames": 9,            # +extend / -trim the last spine clip, in frames (30 fps)
    "fade": false,              # true = fade the dialogue over the added frames (speech runs past the cut)
    "song": null | {"path": "/Volumes/.../song.mp3", "start": 12.0, "db": -13},
    "rename": " TRIAL"          # optional, replaces " V2"/" V3"/... at the end of the name (default " TRIAL")
}}
Every song bed in the project is removed (Babi wants trials silent unless a song is given),
SFX (< 5 s audio clips) stay. Headers = titles with Position y > 200; captions = the rest.
Connected items that ended at the old end follow the new end; nothing runs past it.
Projects get new uids so the import never overwrites the originals.
"""
import sys, json, re, uuid, urllib.parse, subprocess
import xml.etree.ElementTree as ET
from fractions import Fraction as F

SRC, PLAN, OUT = sys.argv[1:4]
tree = ET.parse(SRC); root = tree.getroot()
res = root.find('resources')
A = {a.get('id'): a for a in root.iter('asset')}
plan = json.load(open(PLAN))
FR = F(1, 30)


def t(s):
    s = s.rstrip('s')
    if '/' in s:
        n, d = s.split('/'); return F(int(n), int(d))
    return F(s)


def ts(x):
    x = F(x)
    return f"{x.numerator}s" if x.denominator == 1 else f"{x.numerator}/{x.denominator}s"


def song_asset(path):
    url = 'file://' + urllib.parse.quote(path)
    for a in A.values():
        mr = a.find('media-rep')
        if mr is not None and urllib.parse.unquote(mr.get('src')) == 'file://' + path:
            return a.get('id')
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                                      'stream=sample_rate,channels,duration', '-of', 'json', path],
                                     capture_output=True, text=True).stdout)['streams'][0]
    sr = int(info['sample_rate'])
    aid = f"rTRIAL{len(A)}"
    a = ET.SubElement(res, 'asset', {'id': aid, 'name': path.rsplit('/', 1)[-1].rsplit('.', 1)[0], 'start': '0s',
                                     'duration': ts(F(int(float(info['duration']) * sr), sr)), 'hasAudio': '1',
                                     'audioSources': '1', 'audioChannels': str(info['channels']), 'audioRate': str(sr)})
    ET.SubElement(a, 'media-rep', {'kind': 'original-media', 'src': url})
    A[aid] = a
    return aid


def is_song(el):
    a = A.get(el.get('ref'))
    return el.tag == 'asset-clip' and a is not None and a.get('hasVideo') != '1' and t(el.get('duration')) > 5


for p in list(root.iter('project')):
    name = p.get('name')
    if name not in plan:
        print(f"skip (not in plan): {name}"); continue
    c = plan[name]
    seq = p.find('sequence'); spine = seq.find('spine'); kids = list(spine)
    old_end = t(seq.get('duration')); delta = c.get('end_frames', 0) * FR; new_end = old_end + delta
    nh = nc = 0
    for el in spine.iter('title'):
        pos = next((x for x in el.findall('param') if x.get('name') == 'Position'), None)
        if pos is None: continue
        x, y = map(float, pos.get('value').split())
        if y > 200:
            if c.get('header'):
                tss = list(el.iter('text-style'))
                tss[0].text = c['header']
                for extra in tss[1:]: extra.text = ''
                el.set('name', c['header'].replace('\n', ' ')[:40]); nh += 1
        else:
            pos.set('value', f"{x + c.get('dx', 0):g} {y + c.get('dy', 0):g}"); nc += 1
    music_parent = music_old = None
    for k in kids:
        for m in list(k):
            if is_song(m):
                if music_old is None: music_parent, music_old = k, m
                k.remove(m)
    last = kids[-1]
    last.set('duration', ts(t(last.get('duration')) + delta))
    if c.get('fade') and delta > 0:
        av = last.find('adjust-volume')
        if av is None:
            av = ET.Element('adjust-volume')
            idx = [i for i, ch in enumerate(last) if ch.tag in ('note', 'conform-rate', 'timeMap') or ch.tag.startswith('adjust-')]
            last.insert(max(idx) + 1 if idx else 0, av)
        ET.SubElement(ET.SubElement(av, 'param', {'name': 'amount'}), 'fadeOut', {'type': 'easeIn', 'duration': ts(delta)})
    seq.set('duration', ts(new_end))
    for k in kids:
        ko, ks = t(k.get('offset')), t(k.get('start', '0s'))
        for m in k:
            if m.get('lane') is None or m.get('offset') is None or m.get('duration') is None: continue
            s0 = ko + t(m.get('offset')) - ks; e0 = s0 + t(m.get('duration'))
            if abs(e0 - old_end) <= F(1, 60) or e0 > new_end:
                m.set('duration', ts(max(FR, new_end - s0)))
    song = c.get('song')
    if song:
        aid = song_asset(song['path'])
        parent = music_parent if music_parent is not None else kids[0]
        po, ps = t(parent.get('offset')), t(parent.get('start', '0s'))
        off = t(music_old.get('offset')) if music_old is not None else ps
        s0 = po + off - ps
        ne = ET.SubElement(parent, 'asset-clip', {'ref': aid, 'lane': '-1', 'offset': ts(off), 'name': A[aid].get('name'),
                                                  'start': ts(F(str(song.get('start', 0)))), 'duration': ts(new_end - s0),
                                                  'audioRole': 'music'})
        av = ET.SubElement(ne, 'adjust-volume', {'amount': f"{song.get('db', -17)}dB"})
        ET.SubElement(ET.SubElement(av, 'param', {'name': 'amount'}), 'fadeOut', {'type': 'easeIn', 'duration': '3/2s'})
    new_name = re.sub(r' V\d+$', '', name) + c.get('rename', ' TRIAL')
    p.set('name', new_name); p.set('uid', str(uuid.uuid4()).upper())
    print(f"{new_name}: {float(old_end):.2f}s -> {float(new_end):.2f}s ({c.get('end_frames', 0):+d}f{' fade' if c.get('fade') else ''}), "
          f"header {'changed x%d' % nh if nh else 'kept'}, {nc} captions nudged ({c.get('dx', 0):+},{c.get('dy', 0):+}), "
          f"song: {A[aid].get('name') if song else ('removed' if music_old is not None else 'none')}")

ET.indent(tree, '    ')
open(OUT, 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n\n'
                                       + ET.tostring(root, encoding='unicode') + '\n')
