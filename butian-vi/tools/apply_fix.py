"""apply fix/residue.seg*.json ({"chunk:id": vi}) to out/<chunk>.json after token checks; originals saved once in fix/orig.json"""
import json, glob, os, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(W)
src = open('tools/segs.py').read().split("cmd, c = sys.argv[1]")[0]; g = {'__file__': os.path.abspath('tools/segs.py')}; exec(src, g)
problem = g['problem']
orig = json.load(open('fix/orig.json')) if os.path.exists('fix/orig.json') else {}
fx = {}
for f in sorted(glob.glob('fix/residue.seg*.json')): fx.update(json.load(open(f)))
by = {}
for k, v in fx.items(): c, i = k.split(':'); by.setdefault(c, {})[i] = v
ok = bad = 0
for c, d in by.items():
    E = {str(e['id']): e for e in json.load(open(f'chunks/{c}.json'))}; o = json.load(open(f'out/{c}.json'))
    for i, v in d.items():
        p = problem(E[i], v) if i in E else 'unknown id'
        if p: bad += 1; print('skip', c, i, p); continue
        orig.setdefault(f'{c}:{i}', o[i]); o[i] = v; ok += 1
    json.dump(o, open(f'out/{c}.json', 'w'), ensure_ascii=False, indent=0)
json.dump(orig, open('fix/orig.json', 'w'), ensure_ascii=False, indent=0)
print('applied', ok, 'skipped', bad)
