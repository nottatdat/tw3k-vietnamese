"""Clauses (between punctuation) of LONG strings (>100 chars) that contain a context-dependent decided term
(replacement with " / " alternatives, or flagged win) -> windows/wNN.json [{id, old, terms, src}].
usage: python3 -I tools/windows.py"""
import json, re, os, collections
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
terms = json.load(open(f'{W}/terms.json'))
ctxt = {hv: d['to'] for hv, d in terms.items() if '/' in d['to'] or d.get('win')}
rx = re.compile(r'(?<![\w])(' + '|'.join(r'\s+'.join(map(re.escape, h.split())) for h in sorted(ctxt, key=len, reverse=True)) + r')(?![\w])', re.I)
rows = json.load(open(f'{W}/corpus.json'))
CL = re.compile(r'[^,.;:!?()“”"|｜\n，。；：（）]+')
seen = {}
for r in rows:
    if len(r['vi']) <= 100: continue
    for m in CL.finditer(r['vi']):
        c = m.group(0).strip()
        if len(c) < 6 or c in seen: continue
        hs = {x.group(0).lower(): ctxt[' '.join(x.group(0).lower().split())] for x in rx.finditer(c)}
        if hs: seen[c] = {'old': c, 'terms': hs, 'src': r['src'][:200]}
items = list(seen.values())
os.makedirs(f'{W}/windows', exist_ok=True)
B = 1200
for b in range(0, len(items), B):
    json.dump([{'id': i, **e} for i, e in enumerate(items[b:b + B], b)], open(f'{W}/windows/w{b // B:02d}.json', 'w'), ensure_ascii=False, indent=0)
print('windows', len(items), 'chars', sum(len(e['old']) for e in items), 'batches', (len(items) + B - 1) // B)
