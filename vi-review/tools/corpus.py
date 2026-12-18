"""Collect the final src->vi pairs of every active translation project into corpus.json.
Entry: {"p": project, "i": index in that project's uniq.json (or -1 for TM-only), "src", "vi", "ctx"}.
Resolution mirrors each build.py (TM < agent out < fixes); good enough for a style review.
usage: python3 -I tools/corpus.py"""
import json, glob, os, unicodedata
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the folder holding the *-vi work dirs
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus.json')
nfc = lambda s: unicodedata.normalize('NFC', s)


def ctx_map(d):
    m = {}
    for f in glob.glob(f'{P}/{d}/chunks/*.json'):
        try:
            for e in json.load(open(f)):
                if isinstance(e, dict) and e.get('ctx'): m[e['id']] = e['ctx']
        except Exception:
            pass
    return m


def proj(d, tms=(), outs=('out/c*.json',), name=None):
    texts = json.load(open(f'{P}/{d}/uniq.json')); idx = {s: i for i, s in enumerate(texts)}
    tm = {}
    for f in tms: tm.update(json.load(open(f'{P}/{d}/{f}')))
    tr = {i: tm[s] for i, s in enumerate(texts) if s in tm}
    for pat in outs:
        for f in sorted(glob.glob(f'{P}/{d}/{pat}')):
            for k, v in json.load(open(f)).items(): tr[int(k)] = v
    fx = f'{P}/{d}/fixes.json'
    if os.path.exists(fx):
        for s, v in json.load(open(fx)).items():
            if s in idx: tr[idx[s]] = v
    cm = ctx_map(d)
    return [{'p': name or d, 'i': i, 'src': texts[i], 'vi': nfc(v), 'ctx': cm.get(i, '')} for i, v in sorted(tr.items())]


rows = []
rows += proj('rtz307-vi', name='307')
rows += proj('rtz384lm-vi', tms=('tm384.json',), name='384')
# hx25: the raw NQ layer (tm_base_nq.json), not the reviewed tm_base.json, so finalize.py's NQ route sees NQ-derived rows
_hxb = 'tm_base_nq.json' if os.path.exists(f'{P}/hx25-vi/tm_base_nq.json') else 'tm_base.json'
rows += proj('hx25-vi', tms=(_hxb, '../rtz384lm-vi/tm384.json', 'tm_ming.json'),
             outs=('out/n*.json', 'out/c*.json', 'out/r*.json'), name='hx25')
rows += proj('190e-vi', name='190e')
# Ming 1644 (main + taizi): only its TM survives (tooling died with an old session)
for s, v in json.load(open(f'{P}/hx25-vi/tm_ming.json')).items():
    rows.append({'p': 'ming', 'i': -1, 'src': s, 'vi': nfc(v), 'ctx': ''})
json.dump(rows, open(OUT, 'w'), ensure_ascii=False)
import collections
print(len(rows), dict(collections.Counter(r['p'] for r in rows)))
print('vi chars', {p: sum(len(r['vi']) for r in rows if r['p'] == p) for p in ('307', '384', 'hx25', '190e', 'ming')})
