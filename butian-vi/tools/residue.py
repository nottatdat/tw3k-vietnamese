"""scan agent outputs for TERMS.md 'avoid' forms (when the zh occurs) and a few style slips. usage: residue.py [chunk...]"""
import json, re, sys, glob, os, collections
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = []
for ln in open('sym-vi/TERMS.md', encoding='utf8'):
    if ln.startswith('#') or '|' not in ln: continue
    p = [x.strip() for x in ln.split('|')]
    if len(p) >= 3 and p[1]: T.append((p[0].split('/'), p[1], p[2]))
EXTRA = [(['威望'], 'uy vọng', 'Uy quyền (stat lines)'), (['回合'], 'hiệp', 'lượt'), (['部曲'], 'bộ khúc', 'cánh quân'), (['吕'], 'Lữ ', 'Lã')]
JS = None
if sys.argv[1:2] == ['--json']: JS = sys.argv[2]; sys.argv[1:3] = []
names = sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{W}/out/c*.json') if '.' not in os.path.basename(f)[:-5])
hits = collections.Counter(); ex = {}; rows = []
for n in names:
    c = {str(e['id']): e['zh'] for e in json.load(open(f'{W}/chunks/{n}.json'))}
    o = json.load(open(f'{W}/out/{n}.json'))
    for k, v in o.items():
        z = c.get(k, '')
        for zs, avoid, use in T + EXTRA:
            if any(x in z for x in zs) and re.search(r'(?<![\wÀ-ỹ])' + re.escape(avoid), v, re.I):
                if avoid == 'uy vọng' and not re.search(r'[+\-]\d', z): continue
                hits[(zs[0], avoid, use)] += 1; rows.append({'chunk': n, 'id': k, 'zh': z, 'vi': v, 'avoid': avoid, 'use': use, 'term': zs[0]}); ex.setdefault((zs[0], avoid, use), (n, k, v[:100]))
for k, v in hits.most_common(): print(v, k, ex[k])

if JS: json.dump(rows, open(JS, 'w'), ensure_ascii=False, indent=0); print('rows', len(rows), '->', JS)
