"""Shared opening lines: multi-line rows (mission/event texts) whose English FIRST line is the same
(> 4 words) but whose Vietnamese first line differs get the majority first line (ties: first seen).
Only groups with >= 3 rows, or English first lines listed in firstline_only.json. Key-level fixes.
Run after merge.py; then run merge.py again.   usage: python3 -I tools/firstline.py [--apply]"""
import json, os, sys, collections
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = json.load(open(f'{N}/base.json')); fin = json.load(open(f'{N}/nq_final.json')); pre = json.load(open(f'{N}/pre.json'))
fx = json.load(open(f'{N}/fixes.json'))
extra = set(json.load(open(f'{N}/firstline_only.json'))) if os.path.exists(f'{N}/firstline_only.json') else set()
g = collections.defaultdict(dict)
for k, (en, zh, vi) in b.items():
    if not en or '\n' not in en.strip(): continue
    v = fin.get(k, pre.get(k, vi)) or ''
    if '\n' not in v.strip(): continue
    e1 = en.strip().split('\n')[0].strip()
    if len(e1.split()) > 4: g[e1][k] = v
n = 0
for e1, kv in g.items():
    c = collections.Counter(v.strip().split('\n')[0].strip() for v in kv.values())
    if len(c) < 2 or (len(kv) < 3 and e1 not in extra): continue
    top = c.most_common(1)[0][0]
    print(len(kv), e1[:70], '=>', top[:70])
    for k, v in kv.items():
        lead = v[:len(v) - len(v.lstrip())]; body = v.lstrip()
        first, rest = body.split('\n', 1)
        if first.strip() != top:
            new = lead + top + ('\r' if first.endswith('\r') else '') + '\n' + rest
            if '--apply' in sys.argv: fx[k] = new
            n += 1
if '--apply' in sys.argv: json.dump(fx, open(f'{N}/fixes.json', 'w'), ensure_ascii=False, indent=1)
print('first lines set', n)
