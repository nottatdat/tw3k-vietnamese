#!/usr/bin/env python3
"""Update the letter/space widths inside an already wrap-patched pack (vi_wrap.lua body) to the 2026-12-11 values.
usage: python3 -I patch_wrap_width.py <in.pack> <out.pack>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pack
SUBS = [(b'ww = ww + 0.55;', b'ww = ww + 0.66;'), (b'count = count + 0.3; end;', b'count = count + 0.25; end;'),
        (b'as 0.55, spaces as 0.3.', b'as 0.66, spaces as 0.25 (measured in game: ~0.63 / ~0.2; a line wider than the panel gets its font shrunk).')]
src, out = sys.argv[1], sys.argv[2]
typ, ents = pack.read_pack(src)
files, n = [], 0
for e in ents:
    d = pack.get(src, e)
    if e[0].endswith('.lua') and b'endword' in d:
        for a, b in SUBS[:2]:
            assert d.count(a) == d.count(b'endword') // 5 or d.count(a) >= 1, (e[0], a)
        for a, b in SUBS:
            k = d.count(a); d = d.replace(a, b)
            if a == SUBS[0][0]: n += k
        print('  patched', e[0])
    files.append((e[0], d))
pack.write_pack(out, files, typ & 0xF)
print(out, '| wrap bodies updated:', n)
