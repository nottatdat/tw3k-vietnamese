"""Generic rebuild check: new pack vs the previous release.
- loc rows with Han characters (old vs new; new must not exceed old);
- changed rows: same [[..]] / {{..}} / %x / \\n token multiset as the old row;
- every .lua parses (luac5.1 -p, or luac -p);
- file lists (added / removed).
usage: python3 -I verify_pack.py <old.pack> <new.pack>  -> exit 1 on a failure"""
import sys, os, re, collections, subprocess, tempfile, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'vi-fonts')); import pack
old, new = sys.argv[1:3]
HAN = re.compile('[㐀-鿿\U00020000-\U0003FFFF]')
TOK = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|%[+-]?[a-zA-Z0-9%]|\\n|\n')
def load(p):
    _, ents = pack.read_pack(p); rows = {}; e2 = {}
    for e in ents:
        e2[e[0]] = e
        if e[0].lower().endswith('.loc'):
            for r in pack.read_loc(pack.get(p, e)): rows[(e[0], r[0])] = r[1]
    return rows, e2
ro, eo = load(old); rn, en = load(new)
ho = sum(1 for v in ro.values() if HAN.search(v)); hn = sum(1 for v in rn.values() if HAN.search(v))
newhan = [k for k, v in rn.items() if HAN.search(v) and not HAN.search(ro.get(k, ''))]
tokbad = [k for k, v in rn.items() if k in ro and v != ro[k] and collections.Counter(TOK.findall(v)) != collections.Counter(TOK.findall(ro[k]))]
luac = shutil.which('luac5.1') or shutil.which('luac')
lbad = []; nl = 0
if luac:
    with tempfile.TemporaryDirectory() as td:
        for n, e in en.items():
            if not n.lower().endswith('.lua'): continue
            nl += 1; f = os.path.join(td, 'x.lua'); open(f, 'wb').write(pack.get(new, e))
            r = subprocess.run([luac, '-p', f], capture_output=True, text=True)
            if r.returncode: lbad.append((n, r.stderr.strip()[:200]))
def luahan(p, ents):
    return sum(len(re.findall(r'"[^"\n]*[㐀-鿿][^"\n]*"', pack.get(p, e).decode('utf8', 'replace'))) for n, e in ents.items() if n.lower().endswith('.lua'))
lho, lhn = luahan(old, eo), luahan(new, en)
print(f'lua string literals with Han: old {lho} new {lhn}')
print(f'loc rows {len(rn)} (old {len(ro)}) | rows with Han: old {ho} new {hn} | newly Han {len(newhan)} | token mismatches {len(tokbad)} | '
      f'lua {nl} parsed with {os.path.basename(luac) if luac else "-"}: {len(lbad)} bad | files +{len(set(en)-set(eo))} -{len(set(eo)-set(en))}')
for k in newhan[:5]: print('  HAN', k, rn[k][:100])
for k in tokbad[:5]: print('  TOK', k, '|', ro[k][:100], '=>', rn[k][:100])
for x in lbad[:5]: print('  LUA', x)
if set(eo) - set(en): print('  removed:', sorted(set(eo) - set(en))[:10])
sys.exit(1 if (newhan or tokbad or lbad or hn > ho or lhn > lho) else 0)
