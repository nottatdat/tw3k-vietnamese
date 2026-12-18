"""Seed translation memory (zh -> vi) from packs we already have:
  base: vanilla simplified Chinese (local_cn) paired with NQ Viet hoa by loc key
  ming: Ming 1644 (ming1644.pack + taizi) paired with our ming1644_vi packs by loc key, and Lua strings paired file by file
writes tm_base.json, tm_ming.json
usage: python3 -I tools/tm_build.py [--base-only]"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
from common import HAN, lua_strings
G = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/'
W = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/'
def locs(P):
    _, ents = pack.read_pack(P); out = {}
    for e in sorted((e for e in ents if e[0].lower().endswith('.loc')), key=lambda e: e[0].lower()):
        for k, t, _ in pack.read_loc(pack.get(P, e)): out.setdefault(k, t)
    return out
def pair(zh, vi):
    c = collections.defaultdict(collections.Counter)
    for k, z in zh.items():
        v = vi.get(k)
        if v and HAN.search(z) and not HAN.search(v) and v.strip(): c[z][v] += 1
    return {z: cnt.most_common(1)[0][0] for z, cnt in c.items()}
# NQ text with the reviewed base-game text on top, by key (../vi-review/nq/nq_final.json, 2026-12-18 NQ review)
import unicodedata
nqv = {k: unicodedata.normalize('NFC', v) for k, v in locs(W + '2443361017/NhoQuyen_VietHoa.pack').items()}
_cn = locs(G + 'local_cn.pack')
# raw NQ pairs too: ../vi-review/tools/corpus.py reads them so finalize.py sees which rows came from NQ (and propagates
# the reviewed labels into the mod's own longer strings)
json.dump(pair(_cn, nqv), open('tm_base_nq.json', 'w'), ensure_ascii=False)
_R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'vi-review', 'nq', 'nq_final.json')
rev = json.load(open(_R)) if os.path.exists(_R) else {}
nqv.update({k: v for k, v in rev.items() if k in nqv})
print('nq reviewed rows overlaid', sum(1 for k in rev if k in nqv))
base = pair(_cn, nqv)
json.dump(base, open('tm_base.json', 'w'), ensure_ascii=False); print('base', len(base))
if '--base-only' in sys.argv: sys.exit(0)   # keep tm_ming.json (vi-review/corpus.json's Ming rows are keyed to it)
ming = {}
for zp, vp in [(W + '3817018670/ming1644.pack', W + '3833295543/ming1644_vi.pack'),
               (W + '3824389255/!ming1644_taizi.pack', W + '3833295601/ming1644_taizi_vi.pack')]:
    ming.update(pair(locs(zp), locs(vp)))
    _, ze = pack.read_pack(zp); _, ve = pack.read_pack(vp); vmap = {e[0]: e for e in ve}
    n = 0
    for e in ze:
        if e[0].endswith('.lua') and e[0] in vmap:
            a = [s for _, s in lua_strings(pack.get(zp, e).decode('utf8', 'replace'))]
            vd = pack.get(vp, vmap[e[0]]).decode('utf8', 'replace')
            # vi Lua has the Chinese strings replaced in place; pair by position among all string literals
            import re
            lit = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
            zs = lit.findall(pack.get(zp, e).decode('utf8', 'replace')); vs = lit.findall(vd)
            if len(zs) == len(vs):
                for z, v in zip(zs, vs):
                    if HAN.search(z) and z != v and not HAN.search(v): ming.setdefault(z, v); n += 1
    print(os.path.basename(zp), 'lua pairs', n)
json.dump(ming, open('tm_ming.json', 'w'), ensure_ascii=False); print('ming', len(ming))
