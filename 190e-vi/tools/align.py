"""Flag likely misaligned/garbled translations: length ratio outliers and runs of them per chunk."""
import json, glob, os, re, collections
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
u = json.load(open('uniq.json'))
bad = collections.defaultdict(list)
for f in sorted(glob.glob('out/c*.json')):
    for k, v in json.load(open(f)).items():
        en = u[int(k)]
        if len(en) < 40: continue
        r = len(v) / len(en)
        if r < 0.55 or r > 2.0: bad[os.path.basename(f)].append((int(k), round(r, 2), en[:70], v[:70]))
for f, xs in bad.items():
    print(f, len(xs))
    for x in xs[:4]: print('   ', x)
