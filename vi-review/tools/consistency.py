"""Consistency check inside each zh->vi project: a short all-Han source string (a name or term with its own loc row,
e.g. a unit, building, person, place) has a fixed Vietnamese form; every other string whose Chinese contains that term
should contain the same Vietnamese form. Reports terms whose form is missing in many of the strings that use them.
Output consistency.json {project: [{zh, vi, uses, miss, ex: [[src, vi], ...]}]} sorted by misses.
Optional --after: run every vi through tools/restyle.py first (checks the restyled result).
usage: python3 -I tools/consistency.py [--after]"""
import json, re, os, sys, collections, unicodedata
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, 'tools'))
after = '--after' in sys.argv
if after:
    from restyle import restyle
rows = json.load(open(f'{W}/corpus.json'))
ALLHAN = re.compile(r'^[㐀-鿿]{2,8}$')
def norm(s): return ' '.join(unicodedata.normalize('NFC', s).lower().split())
out = {}
for p in ('307', '384', 'hx25', 'ming'):
    rs = [r for r in rows if r['p'] == p]
    if after: rs = [{**r, 'vi': restyle(r['vi'])} for r in rs]
    gloss = {r['src']: r['vi'] for r in rs if ALLHAN.match(r['src']) and len(r['vi']) < 40}
    # longest-first scan of each source for glossary terms
    byfirst = collections.defaultdict(list)
    for g in sorted(gloss, key=len, reverse=True): byfirst[g[0]].append(g)
    stat = {}
    for r in rs:
        s = r['src']
        if s in gloss or len(s) < 4: continue
        v = norm(r['vi']); i = 0; seen = set()
        while i < len(s):
            hit = None
            for g in byfirst.get(s[i], ()):
                if s.startswith(g, i): hit = g; break
            if hit:
                if hit not in seen:
                    seen.add(hit)
                    st = stat.setdefault(hit, {'zh': hit, 'vi': gloss[hit], 'uses': 0, 'miss': 0, 'ex': []})
                    st['uses'] += 1
                    if norm(gloss[hit]) not in v:
                        st['miss'] += 1
                        if len(st['ex']) < 3 and len(r['vi']) < 300: st['ex'].append([s[:120], r['vi'][:200]])
                i += len(hit)
            else:
                i += 1
    bad = sorted((x for x in stat.values() if x['miss'] >= 2 and x['miss'] / x['uses'] >= 0.3), key=lambda x: -x['miss'])
    out[p] = bad
    print(p, 'glossary', len(gloss), '| terms used in other strings', len(stat), '| inconsistent', len(bad),
          '| misses', sum(x['miss'] for x in bad), '/', sum(x['uses'] for x in stat.values()))
json.dump(out, open(f'{W}/consistency' + ('_after' if after else '') + '.json', 'w'), ensure_ascii=False, indent=0)
