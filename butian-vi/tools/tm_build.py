"""Layered translation memory for Butian (zh -> vi), read-only from other projects:
  low  : exact-string UI matches from hx25 (sym-vi/tm_hx25.json) and Ming (hx25-vi/tm_ming.json + vi-review/final/ming.json);
         short all-Han strings (names, other eras) are dropped from these layers
  < 384: rtz384lm-vi/tm384.json with vi-review/final/384.json applied (Jin-era people for 280 All-Stars)
  < base: vanilla zh -> NQ vi (hx25-vi/tm_base.json): the mod reuses vanilla text, wording must match NQ
  < nqrev: vi-review/nq reviewed vanilla rows, if the NQ review lead has written them (zh -> vi), see NQREV below
Name decisions (Lã for 吕, Đoàn 段, Nhậm 任, Tăng 曾, Trưởng Tôn 长孙) are applied in build.py, not here.
writes tm.json {zh: vi}, tm_layer.json {zh: layer}, vnames.json {zh: vi} (vanilla name rows names_name_* via local_cn x NQ)
usage: python3 -I tools/tm_build.py"""
import json, os, re, sys, glob, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.dirname(W)
HAN = re.compile('[㐀-鿿]')
nfc = lambda s: unicodedata.normalize('NFC', s)
TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]')
def ok(s, v): return v and v.strip() and not HAN.search(v) and sorted(TAG.findall(s)) == sorted(TAG.findall(v))
SHORT = re.compile(r'^[㐀-鿿·]{1,5}$')

base = json.load(open(f'{P}/hx25-vi/tm_base.json'))
t384 = json.load(open(f'{P}/rtz384lm-vi/tm384.json')); f384 = json.load(open(f'{P}/vi-review/final/384.json'))
for k in t384:
    if k in f384: t384[k] = f384[k]
ming = json.load(open(f'{P}/hx25-vi/tm_ming.json')); fming = json.load(open(f'{P}/vi-review/final/ming.json'))
for k, v in ming.items():
    if v in fming: ming[k] = fming[v]
hx = json.load(open(f'{P}/sym-vi/tm_hx25.json'))
NQREV = None
for cand in (f'{P}/vi-review/nq/tm_reviewed.json', f'{P}/vi-review/nq/final.json'):
    if os.path.exists(cand): NQREV = cand; break
nqrev = json.load(open(NQREV)) if NQREV else {}
# NQ review lead's merged output is keyed by loc key: nq_final.json {key: vi}, base.json {key: [en, zh, nq_vi]}
NQF, NQB = f'{P}/vi-review/nq/nq_final.json', f'{P}/vi-review/nq/base.json'
if not nqrev and os.path.exists(NQF) and os.path.exists(NQB):
    import collections as _C
    fin, bas = json.load(open(NQF)), json.load(open(NQB)); votes = _C.defaultdict(_C.Counter)
    for k, v in fin.items():
        b = bas.get(k)
        if b and b[1] and v and v != b[2]: votes[b[1]][v] += 1     # only rows the review actually changed
    nqrev = {z: c.most_common(1)[0][0] for z, c in votes.items()}; NQREV = NQF + ' (changed rows, via base.json)'
print('nqrev layer:', NQREV, len(nqrev))

# NQ short rows are often context-specific (rank titles mapped to generic in-game titles: 骠骑将军 -> "Châu Mục",
# 侍中 -> "Cố Vấn Hoàng Đế"): keep a base row for a short all-Han string only if its syllables read the characters
HVF = {c: set(v) for c, v in json.load(open(f'{P}/vi-review/hv_full.json')).items()}
def reads(k, v):
    ws = re.findall(r"[^\W\d_]+", v.lower())
    return len(ws) == len(k) and all(w in HVF.get(c, ()) for c, w in zip(k, ws))
SHORTB = re.compile(r'^[㐀-鿿]{2,6}$')
tm, layer = {}, {}
for lay, name in ((ming, 'ming'), (hx, 'hx25'), (t384, '384'), (base, 'base'), (nqrev, 'nqrev')):
    n = 0
    for k, v in lay.items():
        if not isinstance(v, str): continue
        v = nfc(v)
        if not HAN.search(k) or not ok(k, v): continue
        if name in ('ming', 'hx25') and SHORT.match(k): continue
        if name in ('base', 'nqrev') and SHORTB.match(k) and not reads(k, v): continue
        if name == 'nqrev' and (layer.get(k) != 'base' or len(k) <= 8 and not re.search(r'[{\[%]', k) and not reads(k, v)): continue  # English-driven rewrites of short rows are context-bound
        tm[k] = v; layer[k] = name; n += 1
    print(f'{name:6s} {n}')
json.dump(tm, open(f'{W}/tm.json', 'w'), ensure_ascii=False)
json.dump(layer, open(f'{W}/tm_layer.json', 'w'), ensure_ascii=False)

# vanilla name rows: local_cn names_name_* x NQ by key (surnames / forenames, used for name hints)
G = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/'
NQ = json.load(open(f'{P}/vi-review/nq_rows.json'))
_, ents = pack.read_pack(G + 'local_cn.pack'); vn = collections.defaultdict(collections.Counter)
for e in ents:
    if not e[0].endswith('.loc'): continue
    for k, t, _ in pack.read_loc(pack.get(G + 'local_cn.pack', e)):
        if k.startswith(('names_name_', 'character_skills', 'frontend_faction_leaders_localised_name', 'factions_screen_name')) and HAN.search(t) and k in NQ:
            v = nfc(NQ[k]).strip()
            if re.fullmatch('[㐀-鿿]{1,4}', t.strip()) and v and not HAN.search(v) and len(v.split()) == len(t.strip()) and all(x[:1].isupper() for x in v.split()):
                vn[t.strip()][v] += 1
vnames = {z: c.most_common(1)[0][0] for z, c in vn.items()}
json.dump(vnames, open(f'{W}/vnames.json', 'w'), ensure_ascii=False)
print('tm.json', len(tm), '| vanilla name rows', len(vnames), '| nq reviewed layer:', NQREV)
