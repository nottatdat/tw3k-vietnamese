"""Public Workshop pack = the local 190e_vi.pack + the 86 patched CA fonts (the local copy relies on vi_fonts_fix.pack).
usage: python3 -I tools/public.py <190e_vi.pack> <out public pack>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'vi-fonts', 'vi_fonts_fix.pack')
src, out = sys.argv[1:3]
typ, ents = pack.read_pack(src); files = [(e[0], pack.get(src, e)) for e in ents]
_, fe = pack.read_pack(FONTS); have = {n.lower() for n, _ in files}
fonts = [(e[0], pack.get(FONTS, e)) for e in fe if e[0].lower().startswith('font\\') and e[0].lower() not in have]
pack.write_pack(out, files + fonts, typ)
print(os.path.basename(out), len(files), 'files +', len(fonts), 'fonts')
