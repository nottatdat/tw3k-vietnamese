"""Apply the effect wording layer (../efx.py) to the effect rows of a finished pack, in place.
For packs built by patching an older release (Ming 1644, Era 384 3.0), whose builds have no row-level hook.
Source text per key: the mod packs given (first pack that has the key wins), else vanilla (nq/base.json: zh or en).
usage: python3 -I efx_pack.py <pack> <zh|en> <mod.pack> [<mod.pack> ...]"""
import os, sys, json, unicodedata
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H); VR = os.path.dirname(E)
sys.path.insert(0, os.path.join(os.path.dirname(VR), 'vi-fonts')); import pack
sys.path.insert(0, E); import efx
p, lang, mods = sys.argv[1], sys.argv[2], sys.argv[3:]
src = {}
for mp in mods:
    _, ents = pack.read_pack(mp)
    for e in sorted(ents, key=lambda e: e[0].lower()):
        if e[0].lower().endswith('.loc') and not e[2]:
            for k, t, _ in pack.read_loc(pack.get(mp, e)):
                src.setdefault(k, t)
for k, v in json.load(open(os.path.join(VR, 'nq', 'base.json'))).items():
    if k.startswith(efx.PFX):
        t = v[1] if lang == 'zh' else v[0]
        if t: src.setdefault(k, t)
typ, ents = pack.read_pack(p); files = []; n = 0
for e in ents:
    d = pack.get(p, e)
    if e[0].lower().endswith('.loc'):
        rows = pack.read_loc(d)
        new = efx.fix_rows(rows, [(k, src.get(k, ''), tt) for k, t, tt in rows], lang=lang)
        if lang == 'zh':   # effect lines inside other rows (faction traits ...): inline rules, by the row's Chinese source
            new = [(k, efx.fix_text(t, src.get(k, '')) if not k.startswith(efx.PFX) else t, tt) for k, t, tt in new]
        c = sum(1 for a, b in zip(rows, new) if a[1] != b[1])
        if c: d = pack.write_loc(new); n += c
    files.append((e[0], d))
if n:
    pack.write_pack(p + '.efx', files, typ & 0xF); os.replace(p + '.efx', p)
print('efx_pack', os.path.basename(p), 'rows changed', n)
