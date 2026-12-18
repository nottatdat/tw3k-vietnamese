"""Lead state on disk (resume after any stop from disk alone).
state.json: {"dispatched": [chunks launched and not known finished], "chunks": {chunk: status}}
status per chunk, derived from disk: done (accepted/ up to date) | merged (out/ only, not validated yet) |
partial:<seg files>/<segs> | todo.
usage: python3 -I tools/state.py                 -> refresh + print summary
       python3 -I tools/state.py dispatch c1 c2   -> mark chunks dispatched
       python3 -I tools/state.py next N           -> print N chunks to launch (partial first, then todo; not dispatched) and mark them
       python3 -I tools/state.py reset            -> clear the dispatched list (after a stop nothing is running)"""
import json, os, sys, glob
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = f'{N}/state.json'
st = json.load(open(P)) if os.path.exists(P) else {'dispatched': [], 'chunks': {}}
chunks = sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{N}/chunks/c*.json'))
def status(c):
    a, o = f'{N}/accepted/{c}.json', f'{N}/out/{c}.json'
    if os.path.exists(a) and os.path.exists(o) and os.path.getmtime(a) >= os.path.getmtime(o): return 'done'
    if os.path.exists(o): return 'merged'
    n = len(json.load(open(f'{N}/chunks/{c}.json'))); ns = (n + 39) // 40
    segs = glob.glob(f'{N}/out/{c}.seg*.json')
    return f'partial:{len(segs)}/{ns}' if segs else 'todo'
args = sys.argv[1:]
if args[:1] == ['reset']: st['dispatched'] = []
if args[:1] == ['dispatch']: st['dispatched'] = sorted(set(st['dispatched']) | set(args[1:]))
st['chunks'] = {c: status(c) for c in chunks}
st['dispatched'] = [c for c in st['dispatched'] if st['chunks'][c] not in ('done', 'merged')]
out = []
if args[:1] == ['next']:
    cand = [c for c in chunks if st['chunks'][c].startswith(('todo', 'partial')) and c not in st['dispatched']]
    cand.sort(key=lambda c: (not st['chunks'][c].startswith('partial'), c))
    out = cand[:int(args[1])]; st['dispatched'] = sorted(set(st['dispatched']) | set(out))
json.dump(st, open(P, 'w'), indent=0)
if out: print('\n'.join(out))
from collections import Counter
cnt = Counter(s.split(':')[0] for s in st['chunks'].values())
print(f'# {dict(cnt)}  dispatched: {len(st["dispatched"])} {" ".join(st["dispatched"])}', file=sys.stderr)
