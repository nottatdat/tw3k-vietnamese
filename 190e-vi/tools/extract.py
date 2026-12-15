"""Collect text to translate for the 190 Expanded playset (English -> Vietnamese).
Writes:
  locs.json   {path: [[key, en, tt], ...]}  top-most copy of every loc file in the playset's content packs
  uniq.json   list of unique English strings that need translation (append-only: ids must stay stable)
  info.json   {en: {"ctx": key, "zh": chinese or ""}}
  tm.json     {en: vi} exact matches from vanilla English -> NQ Viet Hoa
  van_nq.json {key: vi} NQ translation for vanilla keys the mods ship unchanged
  names.json  {names_name key: [en, han]} new/changed name-table rows
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
W = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340'
D = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data'
# playset content packs, top (highest priority) first
PACKS = ['2281892119', '3580632759', '2804293305', '2943131838', '3240150507', '2875547086', '3010906135',
         '3413493195', '2792891564', '2436256199', '2744887602', '1812159400', '1836381931', '2236951583',
         '3452956179', '3339975563', '3566484907', '2423136085']
ZH = W + '/3243505319/!!190_cn_translation.pack'
NQ = W + '/2443361017/NhoQuyen_VietHoa.pack'
SKIP_KEYS = ('names_alt_',)
LETTER = re.compile(r'[A-Za-z]{2}')


def pack_locs(path):
    t, es = pack.read_pack(path)
    for e in es:
        if e[0].lower().endswith('.loc') and not e[2]:
            yield e[0], pack.read_loc(pack.get(path, e))


def flat(path):
    out = {}
    for _, rows in pack_locs(path):
        for k, v, _ in rows: out.setdefault(k, v)
    return out


def main():
    van = {}
    for p in sorted(os.listdir(D)):
        if p.startswith('local_en') and p.endswith('.pack'): van.update(flat(D + '/' + p))
    nq = flat(NQ); zh = flat(ZH)
    locs = {}
    for i in PACKS:
        for p in sorted(os.listdir(W + '/' + i)):
            if p.endswith('.pack'):
                for name, rows in pack_locs(W + '/' + i + '/' + p):
                    locs.setdefault(name, [list(r) for r in rows])   # top-most pack wins for a path
    # effective text per key: first file in (pack priority, path) order -- good enough for dedup
    eff = {}
    for name, rows in locs.items():
        for k, v, _ in rows: eff.setdefault(k, v)
    # English -> NQ from vanilla (only where NQ actually translated it)
    rev = {}
    for k, v in van.items():
        vi = nq.get(k)
        if v and vi and vi != v: rev.setdefault(v, vi)
    van_nq = {k: nq[k] for k, v in eff.items() if van.get(k) == v and k in nq and nq[k] != v}
    tm, info, names = {}, {}, {}
    for k, v in eff.items():
        if k.startswith(SKIP_KEYS) or van.get(k) == v or not LETTER.search(v): continue
        if k.startswith('names_name_'):   # keyed by Han form: one pinyin spelling can be several names
            # the zh translation pack first; names_alt is misaligned for vanilla-range ids (< 1e6) in 190E
            z = zh.get(k, '') if re.search('[㐀-鿿]', zh.get(k, '')) else ''
            if not z and int(k.split('_')[-1]) >= 1000000: z = eff.get('names_alt_name_' + k[len('names_name_'):], '')
            names[k] = [v, z if re.search('[㐀-鿿]', z) else '']; continue
        if v in rev: tm[v] = rev[v]; continue
        if v not in info:
            z = zh.get(k, '')
            info[v] = {'ctx': k, 'zh': z if re.search('[㐀-鿿]', z) else ''}
    old = json.load(open('uniq.json')) if os.path.exists('uniq.json') else []
    seen = set(old)
    uniq = old + sorted((s for s in info if s not in seen), key=lambda s: info[s]['ctx'])
    for f, o in (('locs.json', locs), ('uniq.json', uniq), ('info.json', info), ('tm.json', tm), ('van_nq.json', van_nq), ('names.json', names), ('rev.json', rev)):
        json.dump(o, open(f, 'w'), ensure_ascii=False, indent=0)
    print('names', len(names), 'no han', sum(1 for v in names.values() if not v[1]));print('loc files', len(locs), 'keys', len(eff), 'tm', len(tm), 'van_nq', len(van_nq), 'uniq', len(uniq),
          'chars', sum(len(s) for s in uniq if s in info), 'with zh', sum(1 for s in info if info[s]['zh']))


if __name__ == "__main__": main()
