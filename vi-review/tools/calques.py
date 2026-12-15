"""Find Hán Việt calques in the zh->vi projects: a 2-4 char Chinese word whose Hán Việt reading appears, in lower
case, in the Vietnamese of the same string. Output calques.json sorted by frequency:
[{zh, hv, n (rows), projects{p:n}, cap (rows where it is capitalised), ex: [[p, src, vi], ...]}]
usage: python3 -I tools/calques.py"""
import json, re, collections, itertools, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = json.load(open(f'{W}/corpus.json'))
hv = json.load(open(f'{W}/hv_full.json'))
HANRUN = re.compile(r'[㐀-鿿]+')
SYL = re.compile(r"[^\W\d_]+", re.U)
stats = {}
seen_pair = set()
for r in rows:
    if r['p'] == '190e': continue
    toks = SYL.findall(r['vi'])
    low = [t.lower() for t in toks]
    grams = collections.defaultdict(list)
    for n in (2, 3, 4):
        for i in range(len(low) - n + 1):
            grams[tuple(low[i:i + n])].append(i)
    if not grams: continue
    found = set()
    for run in HANRUN.findall(r['src']):
        for n in (4, 3, 2):
            for i in range(len(run) - n + 1):
                w = run[i:i + n]
                rs = [hv.get(c) for c in w]
                if not all(rs): continue
                for combo in itertools.islice(itertools.product(*rs), 32):
                    if combo in grams:
                        pos = grams[combo][0]
                        capped = all(toks[pos + k][:1].isupper() for k in range(n))
                        found.add((w, ' '.join(combo), capped))
                        break
    # drop sub-words covered by a longer found word with the same reading span
    longer = [(w, h) for w, h, _ in found]
    for w, h, capped in found:
        if any(len(w2) > len(w) and w in w2 and h in h2 for w2, h2 in longer): continue
        key = (w, h)
        s = stats.setdefault(key, {'zh': w, 'hv': h, 'n': 0, 'cap': 0, 'projects': collections.Counter(), 'ex': []})
        s['n'] += 1; s['cap'] += capped; s['projects'][r['p']] += 1
        if not capped and len(s['ex']) < 3 and len(r['vi']) < 400 and (r['p'], r['src']) not in seen_pair:
            s['ex'].append([r['p'], r['src'], r['vi']]); seen_pair.add((r['p'], r['src']))
out = sorted((s for s in stats.values() if s['n'] - s['cap'] >= 2), key=lambda s: -(s['n'] - s['cap']))
json.dump(out, open(f'{W}/calques.json', 'w'), ensure_ascii=False, indent=0)
print('terms', len(out), '| >=5', sum(1 for s in out if s['n'] - s['cap'] >= 5), '| >=20', sum(1 for s in out if s['n'] - s['cap'] >= 20))
for s in out[:60]: print(s['zh'], s['hv'], s['n'] - s['cap'], dict(s['projects']))
