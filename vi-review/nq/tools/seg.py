"""Segment helper for editor workers (crash-safe output).
A chunk is split by position into segments of SEG entries: segment NN (1-based) = entries [(NN-1)*SEG, NN*SEG).
Each finished segment is saved as out/CHUNK.segNN.json ({id: new vi} for changed entries only, {} if none).
A valid seg file on disk means that segment is done; it is never redone or deleted except by merge.

usage:
  python3 -I tools/seg.py CHUNK status        -> segments done / still to do
  python3 -I tools/seg.py CHUNK show NN       -> print the entries of segment NN (one JSON object per line)
  python3 -I tools/seg.py CHUNK check NN      -> validate out/CHUNK.segNN.json (prints "ok ... []" or the bad ids)
  python3 -I tools/seg.py CHUNK merge         -> all segments present and valid -> write out/CHUNK.json, delete segs
"""
import json, os, re, sys, collections as C
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEG = 40
T = re.compile(r"\[\[[^\]]*\]\]|\{\{[^}]*\}\}|%[-+]?[a-zA-Z0-9]|\\n|\n")
D = re.compile(r"\d+")
HAN = re.compile("[㐀-鿿！？：，（）]")
c = sys.argv[1]; cmd = sys.argv[2]
ents = json.load(open(f'{N}/chunks/{c}.json'))
nseg = (len(ents) + SEG - 1) // SEG
def rng(n): return ents[(n - 1) * SEG: n * SEG]
def path(n): return f'{N}/out/{c}.seg{n:02d}.json'
def bad_of(o, allowed):
    i = {e['id']: e for e in allowed}
    bad = []
    for k, v in o.items():
        e = i.get(k)
        if (e is None or not isinstance(v, str) or not v.strip() or HAN.search(v)
                or (C.Counter(T.findall(v)) != C.Counter(T.findall(e['vi'])) and C.Counter(T.findall(v)) != C.Counter(T.findall(e['en'])))
                or (C.Counter(D.findall(v)) != C.Counter(D.findall(e['vi'])) and C.Counter(D.findall(v)) != C.Counter(D.findall(e['en'])))):
            bad.append(k)
    return bad
def seg_ok(n):
    try: o = json.load(open(path(n)))
    except Exception: return None
    return o if isinstance(o, dict) and not bad_of(o, rng(n)) else None
if cmd == 'status':
    if os.path.exists(f'{N}/out/{c}.json'): print(f'{c}: merged out/{c}.json exists - chunk is done'); sys.exit()
    todo = [n for n in range(1, nseg + 1) if seg_ok(n) is None]
    print(f'{c}: {len(ents)} entries, {nseg} segments of {SEG}; done {nseg - len(todo)}; to do: '
          + (' '.join(f'{n:02d}' for n in todo) if todo else 'none - run merge'))
elif cmd == 'show':
    for e in rng(int(sys.argv[3])): print(json.dumps(e, ensure_ascii=False))
elif cmd == 'check':
    n = int(sys.argv[3])
    try: o = json.load(open(path(n)))
    except Exception as ex: print('not valid JSON:', ex); sys.exit(1)
    b = bad_of(o, rng(n)); print('ok' if not b else 'BAD', len(rng(n)), len(o), b)
elif cmd == 'merge':
    todo = [n for n in range(1, nseg + 1) if seg_ok(n) is None]
    if todo: print('missing/invalid segments:', todo); sys.exit(1)
    out = {}
    for n in range(1, nseg + 1): out.update(json.load(open(path(n))))
    b = bad_of(out, ents)
    if b: print('BAD', b); sys.exit(1)
    json.dump(out, open(f'{N}/out/{c}.json', 'w'), ensure_ascii=False, indent=0)
    json.load(open(f'{N}/out/{c}.json'))
    for n in range(1, nseg + 1): os.remove(path(n))
    print('ok', len(ents), len(out), [])
