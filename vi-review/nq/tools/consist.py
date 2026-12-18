"""Consistency report: short English labels (<= 6 words, no markup) that end up with more than one
Vietnamese form across rows after merge (reads nq_final.json + pre.json + base.json).
Prints: count  en  ||  form1 (n) | form2 (n) ...   Most-frequent groups first.
usage: python3 -I tools/consist.py [min_rows]"""
import json, os, re, sys, collections
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = json.load(open(f'{N}/base.json'))
pre = json.load(open(f'{N}/pre.json'))
fin = json.load(open(f'{N}/nq_final.json'))
mn = int(sys.argv[1]) if len(sys.argv) > 1 else 2
g = collections.defaultdict(collections.Counter)
for k, (en, zh, vi) in b.items():
    if not en or k.startswith('names_') or re.search(r'[\[{%#|\n]', en): continue
    e = en.strip()
    if not (1 <= len(e.split()) <= 6) or not re.search(r'[A-Za-z]', e): continue
    v = fin.get(k, pre.get(k, vi))
    if not v: continue
    g[e.lower()][v.strip()] += 1
rows = []
for e, c in g.items():
    if len(c) < 2: continue
    # ignore pure case differences when the English differs in case too
    if len({x.lower() for x in c}) < 2: continue
    rows.append((sum(c.values()), e, c))
rows.sort(key=lambda r: -r[0])
for n, e, c in rows:
    if n < mn: continue
    print(f'{n}\t{e}\t||\t' + ' | '.join(f'{v} ({m})' for v, m in c.most_common()))
print(f'# groups with >1 form: {len(rows)}', file=sys.stderr)
