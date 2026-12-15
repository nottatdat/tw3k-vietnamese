"""Collect lead-approved R/M decisions (review/t*.out.json, minus decisions.json overrides) into terms.json and list
the strings that contain them: affected.json [{p, i, src, vi, ctx, terms{hv: to}}].
decisions.json (lead): {"hv": null} vetoes a decision, {"hv": {"a": "R", "to": "..."}} sets one.
usage: python3 -I tools/affected.py"""
import json, glob, re, os, collections, unicodedata
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cand = {}
for f in sorted(glob.glob(f'{W}/review/t[0-9][0-9].json')):
    for t in json.load(open(f)): cand[t['id']] = t
terms = {}
for f in sorted(glob.glob(f'{W}/review/t[0-9][0-9].out.json')):
    for k, d in json.load(open(f)).items():
        if d.get('a') in ('R', 'M') and int(k) in cand and d.get('to'):
            terms[cand[int(k)]['hv']] = {'a': d['a'], 'to': d['to'], 'zh': cand[int(k)]['zh'], 'n': cand[int(k)]['n'],
                                         **({'note': d['note']} if d.get('note') else {})}
lead = json.load(open(f'{W}/decisions.json')) if os.path.exists(f'{W}/decisions.json') else {}
for hv, d in lead.items():
    if d is None: terms.pop(hv, None)
    else: terms[hv] = {**terms.get(hv, {}), **d}
json.dump(terms, open(f'{W}/terms.json', 'w'), ensure_ascii=False, indent=0)
# match on syllable boundaries, case-insensitive
pats = {hv: re.compile(r'(?<![\w])' + r'\s+'.join(map(re.escape, hv.split())) + r'(?![\w])', re.I) for hv in terms}
first = collections.defaultdict(list)
for hv in terms: first[hv.split()[0]].append(hv)
rows = json.load(open(f'{W}/corpus.json'))
SYL = re.compile(r"[^\W\d_]+", re.U)
out = []
for r in rows:
    low = {s.lower() for s in SYL.findall(r['vi'])}
    hit = {}
    for s in low:
        for hv in first.get(s, ()):
            if pats[hv].search(r['vi']): hit[hv] = terms[hv]['to']
    if hit: out.append({**r, 'terms': hit})
json.dump(out, open(f'{W}/affected.json', 'w'), ensure_ascii=False)
print('terms', len(terms), '| affected strings', len(out), dict(collections.Counter(r['p'] for r in out)),
      '| vi chars', sum(len(r['vi']) for r in out))
