"""Report only (touches nothing): what our other packs would need after the NQ review.
- TM files that hold NQ text as values: how many values are NQ strings that the review changed (nq_map),
  and how many contain a renamed name (name_clashes.tsv NQ form -> our form).
- 190E: names/terms taken from NQ (terms_nq.json, van_nq.json) that now differ.
usage: python3 -I tools/impact.py  -> prints a table; writes impact.json"""
import json, os, re, csv
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.dirname(os.path.dirname(N))
nqmap = json.load(open(f'{N}/nq_map.json'))
final = json.load(open(f'{N}/nq_final.json'))
base = json.load(open(f'{N}/base.json'))
clash = []
with open(f'{N}/name_clashes.tsv') as f:
    for r in csv.reader(f, delimiter='\t'):
        if len(r) >= 3 and r[0] != 'zh' and ' ' in r[1].strip() and r[2] and r[1] != r[2]: clash.append((r[1], r[2]))
clash_re = re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(a) for a, _ in sorted(set(clash), key=lambda x: -len(x[0]))) + r')(?!\w)') if clash else None
files = ['hx25-vi/tm_base.json', 'sym-vi/tm.json', 'sym-vi/tm_hx25.json', 'rtz307-vi/tm384.json',
         'rtz384lm-vi/tm384.json', '190e-vi/tm.json', '190e-vi/terms_nq.json', '190e-vi/van_nq.json']
rep = {}
for rel in files:
    p = f'{P}/{rel}'
    if not os.path.exists(p): continue
    d = json.load(open(p))
    vals = d.values() if isinstance(d, dict) else []
    n = hit = nm = 0
    for v in vals:
        if not isinstance(v, str): continue
        n += 1
        if v in nqmap: hit += 1
        if clash_re and clash_re.search(v): nm += 1
    extra = {}
    if rel.endswith('van_nq.json'):   # loc key -> NQ vi
        extra['keys_changed'] = sum(1 for k, v in d.items() if k in final and final[k] != v)
    rep[rel] = {'values': n, 'nq_strings_changed': hit, 'with_renamed_name': nm, **extra}
for k, v in rep.items(): print(f'{k:28} {v}')
json.dump(rep, open(f'{N}/impact.json', 'w'), indent=1)
