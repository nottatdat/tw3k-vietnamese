"""Lead review of one agent output: validation (ids, Han, tags, numbers) + a random sample.
usage: python3 -I tools/review.py c000 [n_sample]"""
import json, re, sys, random, collections as C
n = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 8
c = json.load(open(f'chunks/{n}.json')); o = json.load(open(f'out/{n}.json'))
N = re.compile(r'\d+'); T = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]'); H = re.compile('[㐀-鿿]')
bad = []
for e in c:
    v = o.get(str(e['id']))
    if v is None: bad.append((e['id'], 'missing')); continue
    v2 = v.replace('\\n', '\n') if '\n' in e['zh'] and '\\n' not in e['zh'] else v
    if H.search(v): bad.append((e['id'], 'han'))
    elif sorted(T.findall(e['zh'])) != sorted(T.findall(v2)): bad.append((e['id'], 'tags'))
    elif C.Counter(N.findall(e['zh'])) - C.Counter(N.findall(v)): bad.append((e['id'], 'nums'))
extra = set(o) - {str(e['id']) for e in c}
print(n, 'in', len(c), 'out', len(o), 'extra', len(extra), 'bad', len(bad), C.Counter(b for _, b in bad))
# length-ratio outliers (possible shifted/dropped content)
odd = [e for e in c if str(e['id']) in o and len(e['zh']) > 25 and not (1.2 < len(o[str(e['id'])]) / len(e['zh']) < 6)]
print('length-ratio outliers', len(odd))
for e in odd[:3]: print('  ODD', e['zh'][:60].replace('\n', ' '), '=>', o[str(e['id'])][:100].replace('\n', ' '))
random.seed(n)
for e in random.sample(c, min(k, len(c))):
    print('-', e['zh'][:90].replace('\n', ' '), '\n  =>', o.get(str(e['id']), '??')[:200].replace('\n', ' '))
