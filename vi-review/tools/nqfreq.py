"""n-gram counts (1-4 syllables, lowercase) of the NQ Việt hoá loc text -> nqfreq.json; also nq_rows.json {key: vi}."""
import sys, os, re, json, collections, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'hx25-vi', 'tools')); import pack
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/2443361017/NhoQuyen_VietHoa.pack'
SYL = re.compile(r"[^\W\d_]+", re.U)
_, es = pack.read_pack(P); rows = {}
for e in sorted(es, key=lambda e: e[0].lower()):
    if e[0].lower().endswith('.loc') and not e[2]:
        for k, v, _ in pack.read_loc(pack.get(P, e)): rows.setdefault(k, unicodedata.normalize('NFC', v))
c = collections.Counter()
for v in rows.values():
    s = [x.lower() for x in SYL.findall(v)]
    for n in (1, 2, 3, 4):
        for i in range(len(s) - n + 1): c[' '.join(s[i:i + n])] += 1
json.dump(dict(c), open(f'{W}/nqfreq.json', 'w'), ensure_ascii=False)
json.dump(rows, open(f'{W}/nq_rows.json', 'w'), ensure_ascii=False)
print('NQ rows', len(rows), 'ngrams', len(c))
