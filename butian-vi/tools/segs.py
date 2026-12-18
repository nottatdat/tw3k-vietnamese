"""Segment-safe chunk outputs (owner rule: finished work must survive a usage-limit stop).
usage:
  segs.py check CHUNK NN    validate out/CHUNK.segNN.json (only its own ids; tokens, no Chinese)  -> prints OK
  segs.py status CHUNK      coverage from out/CHUNK.json + valid seg/part entries; writes chunks/CHUNK.todo.json
                            (entries still missing) and prints: done | covered/total, next seg number
  segs.py merge CHUNK       merge all valid seg/part entries into out/CHUNK.json if every id is covered and
                            valid; deletes seg/part files only after the merged file validates
"""
import json, re, sys, os, glob, collections as C
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = re.compile(r"\d+"); T = re.compile(r"\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]|\|\|"); H = re.compile('[㐀-鿿]')
def entries(c): return json.load(open(f'{W}/chunks/{c}.json'))
def problem(e, v):
    if not isinstance(v, str): return 'not a string'
    if H.search(v): return 'chinese left'
    if sorted(T.findall(e['zh'])) != sorted(T.findall(v)): return 'tags/\\n/%s differ'
    if C.Counter(N.findall(e['zh'])) - C.Counter(N.findall(v)): return 'digits missing'
def load(f):
    try: d = json.load(open(f)); return d if isinstance(d, dict) else None
    except Exception: return None
def pieces(c):
    return sorted(glob.glob(f'{W}/out/{c}.seg*.json')) + sorted(glob.glob(f'{W}/out/{c}.part*.json'))
def collect(c):
    E = {str(e['id']): e for e in entries(c)}; good = {}
    srcs = ([f'{W}/out/{c}.json'] if os.path.exists(f'{W}/out/{c}.json') else []) + pieces(c)
    for f in srcs:
        d = load(f) or {}
        for k, v in d.items():
            if k in E and k not in good and not problem(E[k], v): good[k] = v
    return E, good
def nextseg(c):
    ns = [int(m.group(1)) for f in pieces(c) for m in [re.search(r'\.seg(\d+)\.json$', f)] if m]
    return max(ns) + 1 if ns else 1
cmd, c = sys.argv[1], sys.argv[2]
if cmd == 'check':
    f = f'{W}/out/{c}.seg{int(sys.argv[3]):02d}.json'; d = load(f)
    if d is None: sys.exit(print(f'BAD: {f} is not a JSON object'))
    E = {str(e['id']): e for e in entries(c)}
    bad = [(k, 'not in chunk') for k in d if k not in E] + [(k, p) for k, v in d.items() if k in E for p in [problem(E[k], v)] if p]
    print('OK' if not bad else f'{len(bad)} problems: ' + '; '.join(f'{a} {b}' for a, b in bad[:40]), '| seg entries', len(d))
elif cmd == 'status':
    E, good = collect(c); todo = [e for k, e in E.items() if k not in good]
    tf = f'{W}/chunks/{c}.todo.json'
    if todo: json.dump(todo, open(tf, 'w'), ensure_ascii=False, indent=0)
    elif os.path.exists(tf): os.remove(tf)
    full = os.path.exists(f'{W}/out/{c}.json') and len(good) == len(E) and not pieces(c)
    print(c, 'done' if full else f'{len(good)}/{len(E)} covered, {len(todo)} todo, next seg {nextseg(c):02d}')
elif cmd == 'merge':
    E, good = collect(c)
    if len(good) != len(E): sys.exit(print(f'NOT MERGED: {len(E) - len(good)} ids missing or invalid'))
    tmp = f'{W}/out/{c}.json.tmp'
    json.dump({k: good[k] for k in E}, open(tmp, 'w'), ensure_ascii=False, indent=0); os.replace(tmp, f'{W}/out/{c}.json')
    d = load(f'{W}/out/{c}.json')
    if d and all(not problem(E[k], d.get(k, None) or '') and k in d for k in E):
        for f in pieces(c): os.remove(f)
        tf = f'{W}/chunks/{c}.todo.json'
        if os.path.exists(tf): os.remove(tf)
        print('OK merged', len(d))
    else: print('MERGED FILE FAILED CHECK; seg files kept')
