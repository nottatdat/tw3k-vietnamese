"""Unpack the files with Chinese text from the mod pack into src/main (lua, loc, xml/twui).
usage: python3 -I tools/unpack.py <mod.pack> [dest dir]"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
HANB = re.compile('[㐀-鿿]')
P = sys.argv[1]; DST = sys.argv[2] if len(sys.argv) > 2 else 'src/main'; typ, ents = pack.read_pack(P); n = {}
for e in ents:
    name = e[0]; low = name.lower()
    if not low.endswith(('.lua', '.loc', '.xml', '.twui.xml')): continue
    if e[1] > 40_000_000: continue
    d = pack.get(P, e)
    if low.endswith('.loc'):
        rows = pack.read_loc(d)
        if not any(HANB.search(t) for _, t, _ in rows): continue
    else:
        try: s = d.decode('utf8')
        except UnicodeDecodeError: continue
        if not HANB.search(s): continue
    out = os.path.join(DST, *name.split('\\')); os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(d); ext = low.rsplit('.', 1)[1]; n[ext] = n.get(ext, 0) + 1
print('unpacked', n)
