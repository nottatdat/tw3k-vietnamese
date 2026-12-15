"""Pick Hán Việt terms worth a human-style review: rare in modern news (Leipzig 1M sentences) and not part of NQ's
established game vocabulary. Sources: zh->vi calques (calques.json) and, for the en->vi 190E pack, lowercase
n-grams made only of Hán Việt syllables. Output candidates.json + review/t*.json batches for agents.
usage: python3 -I tools/candidates.py [news_max=50] [nq_max=30] [min_n=3]"""
import json, re, os, sys, collections, unicodedata, random
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEWS = int(sys.argv[1]) if len(sys.argv) > 1 else 50
NQ = int(sys.argv[2]) if len(sys.argv) > 2 else 30
MIN = int(sys.argv[3]) if len(sys.argv) > 3 else 3
nf = json.load(open(f'{W}/newsfreq.json')); nq = json.load(open(f'{W}/nqfreq.json'))
cq = json.load(open(f'{W}/calques.json')); hv = json.load(open(f'{W}/hv_full.json'))
rows = json.load(open(f'{W}/corpus.json'))
SYL = re.compile(r"[^\W\d_]+", re.U)
cand = {}
for s in cq:
    n = s['n'] - s['cap']
    if n < MIN or nf.get(s['hv'], 0) >= NEWS or nq.get(s['hv'], 0) >= NQ: continue
    c = cand.setdefault(s['hv'], {'hv': s['hv'], 'zh': [], 'n': 0, 'proj': collections.Counter(), 'ex': []})
    c['zh'].append(s['zh']); c['n'] += n; c['proj'].update(s['projects'])
    for e in s['ex']:
        if len(c['ex']) < 2: c['ex'].append(e)
# 190E: lowercase 2-3 grams of Hán Việt syllables
hvsyl = {x for v in hv.values() for x in v}
g190 = collections.Counter(); ex190 = {}
for r in rows:
    if r['p'] != '190e': continue
    toks = SYL.findall(r['vi'])
    for n in (2, 3):
        for i in range(len(toks) - n + 1):
            t = toks[i:i + n]
            if any(x[:1].isupper() for x in t): continue
            low = [x.lower() for x in t]
            if not all(x in hvsyl for x in low): continue
            g = ' '.join(low); g190[g] += 1
            if g not in ex190 and len(r['vi']) < 300: ex190[g] = ['190e', r['src'], r['vi']]
for g, n in g190.items():
    if n < MIN or nf.get(g, 0) >= NEWS or nq.get(g, 0) >= NQ: continue
    # skip if a longer candidate already contains it with the same count
    c = cand.setdefault(g, {'hv': g, 'zh': [], 'n': 0, 'proj': collections.Counter(), 'ex': []})
    c['n'] += n; c['proj']['190e'] += n
    if len(c['ex']) < 2 and g in ex190: c['ex'].append(ex190[g])
# drop a bigram fully explained by a trigram candidate with (almost) the same count
for g in [g for g in cand if g.count(' ') == 1]:
    if any(g in h and h != g and cand[h]['n'] >= 0.8 * cand[g]['n'] for h in cand if h.count(' ') >= 2): del cand[g]
out = sorted(cand.values(), key=lambda c: -c['n'])
for c in out:
    c['news'] = nf.get(c['hv'], 0); c['nq'] = nq.get(c['hv'], 0); c['proj'] = dict(c['proj'])
json.dump(out, open(f'{W}/candidates.json', 'w'), ensure_ascii=False, indent=0)
print('candidates', len(out), '| by project', collections.Counter(p for c in out for p in c['proj']))
print('total occurrences', sum(c['n'] for c in out))
# agent batches: ~900 terms each, compact lines
os.makedirs(f'{W}/review', exist_ok=True)
B = 600
for b in range(0, len(out), B):
    batch = []
    for j, c in enumerate(out[b:b + B]):
        ex = [[e[0], e[1][:120], e[2][:170]] for e in c["ex"][:1]]
        batch.append({'id': b + j, 'hv': c['hv'], 'zh': c['zh'][:3], 'n': c['n'], 'news': c['news'], 'ex': ex})
    json.dump(batch, open(f'{W}/review/t{b // B:02d}.json', 'w'), ensure_ascii=False, indent=0)
print('batches', (len(out) + B - 1) // B)
