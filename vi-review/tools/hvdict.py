"""Learn a Han char -> Hán Việt syllable table from name-like pairs (short all-Han source, capitalised vi with the
same syllable count). Output hv.json {char: {syllable: count}}.  usage: python3 -I tools/hvdict.py"""
import json, re, collections, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = json.load(open(f'{W}/corpus.json'))
HAN = re.compile(r'^[㐀-鿿]{1,4}$')
cnt = collections.defaultdict(collections.Counter)
def add(zh, vi):
    syl = vi.replace('-', ' ').split()
    if len(syl) != len(zh): return
    if not all(s[:1].isupper() and s.isalpha() for s in syl): return
    for c, s in zip(zh, syl): cnt[c][s.lower()] += 1
for r in rows:
    if r['p'] != '190e' and HAN.match(r['src']): add(r['src'], r['vi'])
nv = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '190e-vi', 'names_vi.json')))
for zh, vi in nv.items():
    if HAN.match(zh): add(zh, vi)
# keep readings seen at least twice, or the only reading
hv = {}
for c, cc in cnt.items():
    tot = sum(cc.values())
    keep = {s: n for s, n in cc.items() if n >= 2 or n / tot >= 0.5}
    if keep: hv[c] = keep
json.dump(hv, open(f'{W}/hv.json', 'w'), ensure_ascii=False)
print('chars', len(hv), 'syllables', len({s for v in hv.values() for s in v}))
