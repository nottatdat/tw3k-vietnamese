"""check an agent output against its chunk. usage: python3 -I tools/check_out.py c003"""
import json, re, sys, os, collections as C
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n = sys.argv[1]
N = re.compile(r"\d+"); T = re.compile(r"\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]|\|\|")
H = re.compile('[㐀-鿿]')
i = json.load(open(f'{W}/chunks/{n}.json')); o = json.load(open(f'{W}/out/{n}.json'))
bad = []
for e in i:
    k = str(e['id']); v = o.get(k)
    if v is None: bad.append((k, 'missing')); continue
    if H.search(v): bad.append((k, 'chinese left')); continue
    if sorted(T.findall(e['zh'])) != sorted(T.findall(v)): bad.append((k, 'tags/\\n/%s differ')); continue
    if C.Counter(N.findall(e['zh'])) - C.Counter(N.findall(v)): bad.append((k, 'digits missing'))
extra = set(o) - {str(e['id']) for e in i}
if extra: bad.append((sorted(extra)[:5], 'extra ids'))
print('OK' if not bad else f'{len(bad)} problems: ' + '; '.join(f'{a} {b}' for a, b in bad[:40]), '| in', len(i), 'out', len(o))
