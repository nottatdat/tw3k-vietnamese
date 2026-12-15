"""Verify a built songyuanming_vi.pack against the mod pack.
- luac5.1 -p on every Lua file in our pack;
- no Han in any loc row (keys containing names_alt excepted) -> lists leftovers;
- every Lua/loc/twui path of the mod that has Chinese is present in our pack (same path -> ours overrides), plus the
  20-'!' hedge copy of every loc;
- token check over all translated loc rows: same [[..]] {{..}} %x \\n multiset as the mod's row with the same key and file.
usage: python3 -I tools/verify.py <our.pack>"""
import sys, os, re, subprocess, tempfile, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
MOD = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3848719508/!yuanmo_sym_core.pack'
P = sys.argv[1]
HAN = re.compile('[㐀-鿿]')
TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]')
_, ours = pack.read_pack(P); om = {e[0]: e for e in ours}
_, mods = pack.read_pack(MOD); mm = {e[0]: e for e in mods}
# 1. luac
bad_lua = []
with tempfile.TemporaryDirectory() as td:
    for e in ours:
        if e[0].endswith('.lua'):
            f = os.path.join(td, 'x.lua'); open(f, 'wb').write(pack.get(P, e))
            r = subprocess.run(['luac5.1', '-p', f], capture_output=True, text=True)
            if r.returncode: bad_lua.append((e[0], r.stderr.strip()))
nlua = sum(1 for e in ours if e[0].endswith('.lua'))
print(f'luac5.1 -p: {nlua - len(bad_lua)}/{nlua} ok'); [print('  LUA FAIL', a, b) for a, b in bad_lua]
# 2./4. loc rows
han_rows, tag_bad, nrows = [], [], 0
for e in ours:
    if not e[0].endswith('.loc'): continue
    rows = pack.read_loc(pack.get(P, e))
    src = {k: t for k, t, _ in pack.read_loc(pack.get(MOD, mm[e[0]]))} if e[0] in mm else {}
    for k, t, _ in rows:
        nrows += 1
        if HAN.search(t) and 'names_alt' not in k: han_rows.append((e[0], k, t))
        if k in src and sorted(TAG.findall(src[k])) != sorted(TAG.findall(t)): tag_bad.append((e[0], k))
uniq_han = {(k, t) for _, k, t in han_rows}
print(f'loc rows: {nrows} | rows with Han: {len(han_rows)} ({len(uniq_han)} distinct key/text) | token mismatches: {len(tag_bad)}')
for k, t in sorted(uniq_han)[:40]: print('  HAN', k, '|', t[:80].replace('\n', ' '))
for f, k in tag_bad[:20]: print('  TAG', f, k)
# 3. override coverage
need = [n for n in mm if n.lower().endswith(('.lua', '.loc', '.xml')) and n in om]
missing = []
for n, e in mm.items():
    low = n.lower()
    if not low.endswith(('.lua', '.loc', '.xml')) or n in om: continue
    d = pack.get(MOD, e)
    if low.endswith('.loc'):
        if any(HAN.search(t) for _, t, _ in pack.read_loc(d)): missing.append(n)
    else:
        try:
            if HAN.search(d.decode('utf8')): missing.append(n)
        except UnicodeDecodeError: pass
hedges = [n for n in om if n.startswith('text\\' + '!' * 20 + 'vi_')]
nloc = sum(1 for n in om if n.endswith('.loc') and not n.startswith('text\\' + '!' * 20))
print(f'same-path overrides: {len(need)} | mod files with Chinese not overridden: {len(missing)} | loc {nloc}, hedge copies {len(hedges)}')
for n in missing: print('  NOT OVERRIDDEN', n)
print('fonts (.cuf):', sum(1 for n in om if n.endswith('.cuf')))
sys.exit(1 if bad_lua or missing or len(hedges) != nloc else 0)
