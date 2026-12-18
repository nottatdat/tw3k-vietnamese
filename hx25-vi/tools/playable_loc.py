"""Re-apply the playable packs' Vietnamese frontend labels without rebuilding them (playable.py needs the RON schema
from an old session scratchpad). Same label rules as build.py (reviewed base game, NQ review 2026-12-18):
'Độ khó ban đầu:' -> 'Khởi đầu:', 'Phong cách trọng tâm:' -> 'Lối chơi tập trung:'. Every other file is copied byte for byte.
usage: python3 -I tools/playable_loc.py <in.pack> <out.pack>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
LAB = [('Độ khó ban đầu: ', 'Khởi đầu: '), ('Phong cách trọng tâm: ', 'Lối chơi tập trung: ')]
src, out = sys.argv[1:3]
typ, ents = pack.read_pack(src); files = []; n = 0
for e in ents:
    d = pack.get(src, e)
    if e[0].lower().endswith('.loc'):
        rows = []
        for k, t, tt in pack.read_loc(d):
            for a, b in LAB:
                if t.startswith(a): t = b + t[len(a):]; n += 1
            rows.append((k, t, tt))
        d = pack.write_loc(rows)
    files.append((e[0], d))
pack.write_pack(out, files, typ)
print(os.path.basename(out), len(files), 'files | labels changed', n)
