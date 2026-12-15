"""Unique short (<=100 chars) translated strings -> polish/pNN.json batches with per-entry term hints.
Skips bare names (<=4 all-capitalised words whose source is a short name). Entry id = index into polish/index.json.
usage: python3 -I tools/polish_batches.py [batch_size]"""
import json, re, os, sys, collections
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
rows = json.load(open(f'{W}/corpus.json')); terms = json.load(open(f'{W}/terms.json'))
pats = {hv: re.compile(r'(?<![\w])' + r'\s+'.join(map(re.escape, hv.split())) + r'(?![\w])', re.I) for hv in terms}
first = collections.defaultdict(list)
for hv in terms: first[hv.split()[0]].append(hv)
SYL = re.compile(r"[^\W\d_]+")
NAMEK = re.compile(r'^(names_|.*_onscreen_name_.*_(general|hero)_)')
seen = {}; order = []
for r in rows:
    v = r['vi']
    if len(v) > 100 or not SYL.search(v): continue
    w = v.split()
    if len(w) <= 4 and all(x[:1].isupper() for x in w) and re.fullmatch(r"[\w\s'-]+", v) and (
            re.fullmatch(r'[㐀-鿿]{1,4}', r['src']) or NAMEK.match(r['ctx'])): continue
    if v in seen: continue
    e = {'vi': v, 'src': r['src'][:140], 'p': r['p']}
    if r['ctx']: e['ctx'] = r['ctx'][:70]
    hit = {}
    for s in {x.lower() for x in SYL.findall(v)}:
        for hv in first.get(s, ()):
            if pats[hv].search(v): hit[hv] = terms[hv]['to']
    if hit: e['terms'] = hit
    seen[v] = e; order.append(e)
# group by project, then ctx prefix, for coherent batches
order.sort(key=lambda e: (e['p'], e.get('ctx', '~')[:30], e['src']))
os.makedirs(f'{W}/polish', exist_ok=True)
json.dump([e['vi'] for e in order], open(f'{W}/polish/index.json', 'w'), ensure_ascii=False)
for b in range(0, len(order), B):
    json.dump([{'id': i, **e} for i, e in enumerate(order[b:b + B], b)], open(f'{W}/polish/p{b // B:02d}.json', 'w'),
              ensure_ascii=False, indent=0)
print('entries', len(order), 'with hints', sum('terms' in e for e in order), 'batches', (len(order) + B - 1) // B)
