"""Rebuild the Era 384 3.0 packs (Workshop 3834136669 main, 3834136758 economy) whose own build tooling is gone.
They share the 384 translation lineage with rtz384lm-vi, so final/384.json {zh: new vi} carries over:
an old vi string is rewritten when, for the same zh source, the 384 corpus held exactly that old vi (the zh comes from the
3.0 mod packs by loc key). The resulting {old vi: new vi} map (unambiguous pairs only) plus a key map goes through
tools/patch_pack.py, which rewrites loc rows and Lua literals.
usage: python3 -I tools/r384v3_rebuild.py <in_main.pack> <in_econ.pack> <out_dir>"""
import json, os, sys, subprocess, tempfile, collections
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(W), 'hx25-vi', 'tools'))
import pack
WS = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/'
MODS = {'main': WS + '3808594996/!rtz_era_384.pack', 'econ': WS + '3817729597/!0_rtz384_building_economy.pack'}
inm, ine, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
fin = json.load(open(f'{W}/final/384.json'))
old = collections.defaultdict(set)
for r in json.load(open(f'{W}/corpus.json')):
    if r['p'] == '384': old[r['src']].add(r['vi'])
def zh_by_key(p):
    _, ents = pack.read_pack(p); z = {}
    for e in ents:
        if e[0].lower().endswith('.loc'):
            for k, v, _t in pack.read_loc(pack.get(p, e)): z.setdefault(k, v)
    return z
for tag, src in (('main', inm), ('econ', ine)):
    zk = zh_by_key(MODS[tag])
    pairs = collections.defaultdict(set); keys = {}
    _, ents = pack.read_pack(src)
    for e in ents:
        if not e[0].lower().endswith('.loc'): continue
        for k, v, _t in pack.read_loc(pack.get(src, e)):
            z = zk.get(k)
            if z in fin and v in old[z] and fin[z] != v: keys[k] = fin[z]; pairs[v].add(fin[z])
    # Lua literals: the same zh->old vi pairs, wherever the old vi string is unambiguous across the corpus
    for z, n in fin.items():
        for v in old.get(z, ()):
            pairs[v].add(n)
    m = {v: next(iter(s)) for v, s in pairs.items() if len(s) == 1 and len(v) > 1}
    m['__key__'] = keys
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(m, f, ensure_ascii=False); mp = f.name
    dst = os.path.join(out, os.path.basename(src))
    r = subprocess.run([sys.executable, '-I', f'{W}/tools/patch_pack.py', src, dst, mp], capture_output=True, text=True)
    print(tag, 'key rows', len(keys), 'map', len(m) - 1, '|', r.stdout.strip()[-200:], r.stderr.strip()[-300:])
    os.remove(mp)
    # effect wording layer (vi-review/effects): one form per effect label, by the mod's Chinese source
    r = subprocess.run([sys.executable, '-I', f'{W}/effects/tools/efx_pack.py', dst, 'zh', MODS[tag]] + ([MODS['main']] if tag == 'econ' else []),
                       capture_output=True, text=True)
    print(' ', r.stdout.strip()[-200:], r.stderr.strip()[-300:])
