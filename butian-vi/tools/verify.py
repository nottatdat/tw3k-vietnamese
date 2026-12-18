"""Verify a built butian_vi.pack against the mod pack.
- luac5.1 -p on every Lua file in our pack;
- loc rows: Han left (in-scope keys only), token multiset equal to the mod's row (same key, same file);
- every non-dormant loc file of the mod with Chinese is overridden at the same path + 20-'!' hedge copy;
- lt_frontend_flags NAMES: no two leader names collapse to one Vietnamese key inside a campaign table.
usage: python3 -I tools/verify.py <our.pack>"""
import sys, os, re, subprocess, tempfile, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
from extract import dormant, dormant_key
MOD = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3824875707/zz_lt_sanguo_juben.pack'
P = sys.argv[1]
HAN = re.compile('[㐀-鿿]')
TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]|\|\|')
_, ours = pack.read_pack(P); om = {e[0]: e for e in ours}
_, mods = pack.read_pack(MOD); mm = {e[0]: e for e in mods}
bad_lua = []
with tempfile.TemporaryDirectory() as td:
    for e in ours:
        if e[0].endswith('.lua'):
            f = os.path.join(td, 'x.lua'); open(f, 'wb').write(pack.get(P, e))
            r = subprocess.run(['luac5.1', '-p', f], capture_output=True, text=True)
            if r.returncode: bad_lua.append((e[0], r.stderr.strip()))
nlua = sum(1 for e in ours if e[0].endswith('.lua'))
print(f'luac5.1 -p: {nlua - len(bad_lua)}/{nlua} ok'); [print('  LUA FAIL', a, b) for a, b in bad_lua]
han, tagbad, n = collections.Counter(), [], 0
for e in ours:
    if not e[0].endswith('.loc') or '!!!!!!!!' in e[0]: continue
    src = {k: t for k, t, _ in pack.read_loc(pack.get(MOD, mm[e[0]]))} if e[0] in mm else {}
    for k, t, _ in pack.read_loc(pack.get(P, e)):
        n += 1
        if HAN.search(t) and not dormant_key(k): han[e[0]] += 1
        if k in src and sorted(TAG.findall(src[k])) != sorted(TAG.findall(t)): tagbad.append((e[0], k))
print(f'loc rows {n} | in-scope rows still Chinese {sum(han.values())} {dict(han)} | token mismatches {len(tagbad)}', tagbad[:10])
miss = []
for nme, e in mm.items():
    if nme.lower().endswith('.loc') and not dormant(nme) and nme not in om:
        if any(HAN.search(t) for _, t, _ in pack.read_loc(pack.get(MOD, e))): miss.append(nme)
hed = [x for x in om if x.startswith('text\\' + '!' * 20)]
print('mod loc files with Chinese not overridden:', miss, '| hedge copies', len(hed), '| fonts', sum(1 for x in om if x.endswith('.cuf')))
fl = [x for x in om if x.endswith('lt_frontend_flags.lua')]
coll = 0
if fl:
    d = pack.get(P, om[fl[0]]).decode('utf8')
    for blk in re.findall(r'\["lt_\w+"\] = \{(.*?)\n\t\}', d, re.S):
        ks = re.findall(r'\["([^"]+)"\]\s*=\s*"', blk)
        c = collections.Counter(ks); coll += sum(v - 1 for v in c.values() if v > 1)
        for k, v in c.items():
            if v > 1: print('  NAMES collision', k, v)
print('NAMES key collisions:', coll)
sys.exit(1 if bad_lua or miss else 0)
