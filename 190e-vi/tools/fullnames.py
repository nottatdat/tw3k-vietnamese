"""Full-name glossary from character_generation_templates (vanilla + playset packs).
usage: fullnames.py  -> fullnames.json {en "Family Forename": [vi candidates...]}, needs names_vi.json {han: vi} for new names"""
import sys, os, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack, db
from extract import flat, D, NQ, W, PACKS
T = 'character_generation_templates_tables'
def templates(path):
    t, es = pack.read_pack(path)
    for e in es:
        if e[0].startswith('db\\' + T + '\\') and not e[2]:
            try: _, _, f, rows = db.read(T, pack.get(path, e))
            except Exception as ex: print('skip', path, e[0], ex); continue
            for r in rows: yield r[0], r[1], r[2]
tpl = {}
for p in sorted(os.listdir(D)):
    if p.endswith('.pack') and not p.startswith('local_'):
        for k, fo, fa in templates(D + '/' + p): tpl[k] = (fa, fo)
for i in reversed(PACKS):   # lower priority first, top-most overrides
    for p in os.listdir(W + '/' + i):
        if p.endswith('.pack'):
            for k, fo, fa in templates(W + '/' + i + '/' + p): tpl[k] = (fa, fo)
en = {}
for p in sorted(os.listdir(D)):
    if p.startswith('local_en') and p.endswith('.pack'): en.update(flat(D + '/' + p))
nq = flat(NQ)
names = json.load(open('names.json')); nvi = json.load(open('names_vi.json')) if os.path.exists('names_vi.json') else {}
for k, (e, h) in names.items(): en[k] = e
def vi(i):
    k = 'names_name_%d' % i
    if k in names: return nvi.get(names[k][1] or names[k][0])
    v = nq.get(k); return v if v and v != en.get(k) else None
out = collections.defaultdict(collections.Counter); miss = 0
for k, (fa, fo) in tpl.items():
    if not fo: continue
    e = ' '.join(x for x in (en.get('names_name_%d' % fa, '') if fa else '', en.get('names_name_%d' % fo, '')) if x)
    parts = [vi(fa) if fa else '', vi(fo)]
    if not e or None in parts: miss += 1; continue
    out[e][' '.join(x for x in parts if x)] += 1
res = {e: [v for v, _ in c.most_common()] for e, c in out.items()}
json.dump(res, open('fullnames.json', 'w'), ensure_ascii=False, indent=0)
print('templates', len(tpl), 'names', len(res), 'ambiguous', sum(len(v) > 1 for v in res.values()), 'missing vi', miss)
