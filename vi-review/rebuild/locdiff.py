"""Diff the loc rows (and Lua/other text files) of two packs.
usage: python3 -I locdiff.py <old.pack> <new.pack> <label> [nsamples]
Prints counts + samples and appends a JSON line to rebuild/diffs.jsonl (label, counts, samples)."""
import sys, os, json, re, collections, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'vi-fonts')); import pack
old, new, label = sys.argv[1:4]; ns = int(sys.argv[4]) if len(sys.argv) > 4 else 8
def load(p):
    _, ents = pack.read_pack(p); rows = {}; files = {}
    for e in ents:
        n = e[0]
        if n.lower().endswith('.loc'):
            for r in pack.read_loc(pack.get(p, e)): rows[(n, r[0])] = r[1]
        else: files[n] = e
    return rows, files, ents
ro, fo, eo = load(old); rn, fn, en = load(new)
ch = [k for k in rn if k in ro and ro[k] != rn[k]]
add = [k for k in rn if k not in ro]; rem = [k for k in ro if k not in rn]
# distinct keys changed (a key appears in the loc + its hedge copy)
keys = {k[1] for k in ch}
import hashlib
def h(p, e): return hashlib.md5(pack.get(p, e)).hexdigest()
fch = [n for n in fn if n in fo and not n.lower().startswith('font') and h(new, fn[n]) != h(old, fo[n])]
fadd = sorted(set(fn) - set(fo)); frem = sorted(set(fo) - set(fn))
first = {}
for k in sorted(ch): first.setdefault(k[1], k)
random.seed(1); smp = random.sample(sorted(first.values()), min(ns, len(first)))
def snip(a, b, w=60):
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]: i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]: j += 1
    s0 = max(0, i - w)
    return ('…' if s0 else '') + a[s0:len(a) - j + 15].replace('\n', ' '), ('…' if s0 else '') + b[s0:len(b) - j + 15].replace('\n', ' ')
out = {'label': label, 'rows_changed': len(ch), 'keys_changed': len(keys), 'rows_added': len(add), 'rows_removed': len(rem),
       'nonloc_files_changed': fch, 'files_added': fadd[:20], 'files_removed': frem[:20],
       'samples': [[k[1], *snip(ro[k], rn[k])] for k in smp]}
print(json.dumps({k: v for k, v in out.items() if k != 'samples'}, ensure_ascii=False))
for k, a, b in out['samples']: print(' ', k, '|', a, '=>', b)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'diffs.jsonl'), 'a') as f: f.write(json.dumps(out, ensure_ascii=False) + '\n')
