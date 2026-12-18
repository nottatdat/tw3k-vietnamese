"""Extract NQ Viet hoa rows aligned with vanilla English (local_en) and simplified Chinese (local_cn) by loc key.
writes base.json {key: [en, zh, nq]} (NQ rows only, first file in sorted path order wins, like the game)."""
import sys, os, json, unicodedata
sys.path.insert(0, 'hx25-vi/tools'); import pack
D = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/'
NQ = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/2443361017/NhoQuyen_VietHoa.pack'
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def locs(P):
    _, es = pack.read_pack(P); out = {}; files = {}
    for e in sorted((e for e in es if e[0].lower().endswith('.loc') and not e[2]), key=lambda e: e[0].lower()):
        for k, t, _ in pack.read_loc(pack.get(P, e)):
            if k not in out: out[k] = t; files[k] = e[0]
    return out, files
en, _ = locs(D + 'local_en.pack'); zh, _ = locs(D + 'local_cn.pack'); nq, nf = locs(NQ)
base = {k: [en.get(k), zh.get(k), unicodedata.normalize('NFC', v)] for k, v in nq.items()}
json.dump(base, open(f'{W}/base.json', 'w'), ensure_ascii=False)
json.dump(nf, open(f'{W}/nq_files.json', 'w'), ensure_ascii=False)
print('en', len(en), 'zh', len(zh), 'nq', len(nq), 'nq without en', sum(1 for v in base.values() if v[0] is None),
      'en keys not in nq', sum(1 for k in en if k not in nq))
