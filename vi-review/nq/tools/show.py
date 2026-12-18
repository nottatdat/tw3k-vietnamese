"""Spot-check: print en / old / new for n random accepted entries of a chunk (or given ids).
usage: python3 -I tools/show.py cNNN [n|id ...]"""
import json, sys, os, random
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = sys.argv[1]
ch = {e['id']: e for e in json.load(open(f'{N}/chunks/{c}.json'))}
a = json.load(open(f'{N}/accepted/{c}.json'))
ids = [x for x in sys.argv[2:] if x in ch]
if not ids:
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    random.seed(c); ids = random.sample(sorted(a), min(n, len(a)))
for i in ids:
    e = ch[i]
    print(f"== {i} {e['ctx'][:70]}\nEN : {e['en'][:400]}\nOLD: {e['vi'][:400]}\nNEW: {a.get(i, '(unchanged)')[:400]}")
