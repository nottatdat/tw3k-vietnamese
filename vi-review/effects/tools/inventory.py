"""Inventory of effect labels across every Vietnamese pack we ship.
For each pack: every effective loc row with key effects_description_<effect>; source text = the mod's own row
(Chinese mods; English for 190e), else vanilla (zh from local_cn, en from local_en via nq/base.json).
Vanilla: vi = vi_fonts_fix row (nq gaps / nq review) else NQ's row.
Writes ../inventory.json and ../inventory.tsv.
usage: python3 -I tools/inventory.py [--stage DIR]"""
import os, sys, json, re, glob, collections, unicodedata
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H); VR = os.path.dirname(E); PG = os.path.dirname(VR)
sys.path.insert(0, os.path.join(PG, 'vi-fonts')); import pack
sys.path.insert(0, H); from norm import label, vlabel, split_title, is_label
WS = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340'
ST = os.path.join(VR, 'rebuild', 'stage')
if '--stage' in sys.argv: ST = sys.argv[sys.argv.index('--stage') + 1]
PFX = 'effects_description_'
# pack id -> (our packs, source mod workshop ids in priority order, source language)
PACKS = {
    '307': ([f'{ST}/307/rtz307bc_vi.pack'], ['3850414119'], 'zh'),
    '384v3': ([f'{ST}/384v3/rtz384_vi.pack', f'{ST}/384v3/rtz384_econ_vi.pack'], ['3817729597', '3808594996'], 'zh'),
    '384lm': ([f'{ST}/384lm/rtz384_40_vi.pack'], ['3852748937'], 'zh'),
    '1127': ([f'{ST}/hx25/shaosong1127_vi.pack'], ['3852255551', '3852251645', '3852244125'], 'zh'),
    '1360': ([f'{ST}/hx25/yuanmo1360_vi.pack'], ['3852248656', '3852245165', '3852244125'], 'zh'),
    '190e': ([f'{ST}/190e/190e_vi.pack'], None, 'en'),
    'sym': ([f'{ST}/sym/songyuanming_vi.pack'], ['3848719508', '3848719447'], 'zh'),
    'ming': ([f'{ST}/ming/ming1644_battle_vi.pack', f'{ST}/ming/ming1644_taizi_vi.pack', f'{ST}/ming/ming1644_vi.pack'],
             ['3832549128', '3829202140', '3829329876', '3824389255', '3817018670'], 'zh'),
    'butian': ([sys.argv[sys.argv.index('--butian') + 1] if '--butian' in sys.argv else os.path.join(PG, 'butian-vi', 'release', 'butian_vi.pack')], ['3824875707'], 'zh'),
}


def pack_rows(path, pfx=PFX):
    """effective rows of one pack: first loc file in sorted path order wins per key. -> {key: (text, file)}"""
    out = {}
    _, ents = pack.read_pack(path)
    for e in sorted(ents, key=lambda e: e[0].lower()):
        if not e[0].lower().endswith('.loc') or e[2]: continue
        for k, t, _ in pack.read_loc(pack.get(path, e)):
            if k.startswith(pfx) and k not in out: out[k] = (unicodedata.normalize('NFC', t), e[0])
    return out


def mod_rows(ids):
    out = {}
    for i in ids:
        for p in sorted(glob.glob(f'{WS}/{i}/*.pack')):
            for k, v in pack_rows(p).items(): out.setdefault(k, v)
    return out


def main():
    base = json.load(open(os.path.join(VR, 'nq', 'base.json')))
    van_en = {k: v[0] for k, v in base.items() if k.startswith(PFX) and v[0]}
    van_zh = {k: v[1] for k, v in base.items() if k.startswith(PFX) and v[1]}
    nq = pack_rows(os.path.join(WS, '2443361017', 'NhoQuyen_VietHoa.pack'))
    fx = pack_rows(sys.argv[sys.argv.index('--fix') + 1] if '--fix' in sys.argv else os.path.join(PG, 'vi-fonts', 'vi_fonts_fix.pack'))
    # 190e: effective English per key from extract.py's locs.json (top-most copy of each file)
    locs = json.load(open(os.path.join(PG, '190e-vi', 'locs.json')))
    e190 = {}
    for name in sorted(locs, key=str.lower):
        for k, v, _ in locs[name]:
            if k.startswith(PFX): e190.setdefault(k, v)
    recs = []   # one record per (pack, key)
    vkeys = sorted(set(van_en) | set(van_zh))
    for k in vkeys:
        vi = (fx.get(k) or nq.get(k) or (None, None))[0]
        if not vi: continue
        recs.append({'pack': 'vanilla', 'key': k, 'en': van_en.get(k, ''), 'zh': van_zh.get(k, ''), 'vi': vi,
                     'src': 'fix' if k in fx else 'nq'})
    for pid, (ours, ids, lang) in PACKS.items():
        mine = {}
        for p in ours:
            if not os.path.exists(p): print('MISSING', p); continue
            for k, v in pack_rows(p).items(): mine.setdefault(k, v)
        src = mod_rows(ids) if ids else {k: (v, '') for k, v in e190.items()}
        n = 0
        for k, (vi, f) in mine.items():
            s = src.get(k, (None,))[0]
            rec = {'pack': pid, 'key': k, 'file': f, 'vi': vi, 'modrow': s is not None}
            if lang == 'zh':
                rec['zh'] = s if s is not None else van_zh.get(k, '')
                rec['en'] = van_en.get(k, '') if (s is None or s == van_zh.get(k)) else ''
            else:
                rec['en'] = s if s is not None else van_en.get(k, '')
                rec['zh'] = van_zh.get(k, '') if (s is None or s == van_en.get(k)) else ''
            recs.append(rec); n += 1
        print(pid, n, 'effect rows')
    for r in recs:
        src = r['zh'] or r['en']
        r['is_label'] = is_label(src)
        r['lzh'] = label(split_title(r['zh'])[1]) if r['zh'] else ''
        r['len'] = label(split_title(r['en'])[1]) if r['en'] else ''
        r['lvi'] = vlabel(split_title(r['vi'])[1])
    # group by source label: zh first (Chinese mods + vanilla), en for English-only rows
    groups = collections.defaultdict(list)
    for i, r in enumerate(recs):
        if not r['is_label']: continue
        g = ('zh:' + r['lzh']) if r['lzh'] else ('en:' + r['len']) if r['len'] else None
        if g: groups[g].append(i)
    # vanilla rows bridge zh <-> en: an en-only group joins the zh group of the vanilla rows with the same en label
    en2zh = collections.Counter()
    for r in recs:
        if r['lzh'] and r['len']: en2zh[(r['len'], r['lzh'])] += 1
    best = {}
    for (en, zh), c in en2zh.most_common():
        best.setdefault(en, zh)
    for g in [g for g in groups if g.startswith('en:')]:
        zh = best.get(g[3:])
        if zh and 'zh:' + zh in groups: groups['zh:' + zh] += groups.pop(g)
    inv = {}
    for g, idx in groups.items():
        forms = collections.defaultdict(lambda: {'n': 0, 'packs': collections.Counter(), 'raw': collections.Counter()})
        for i in idx:
            r = recs[i]; key = r['lvi'].casefold()
            forms[key]['n'] += 1; forms[key]['packs'][r['pack']] += 1; forms[key]['raw'][r['lvi']] += 1
        en = collections.Counter(recs[i]['len'] for i in idx if recs[i]['len'])
        inv[g] = {'en': en.most_common(1)[0][0] if en else '', 'n': len(idx),
                  'forms': {max(v['raw'], key=v['raw'].get): {'n': v['n'], 'packs': dict(v['packs'])}
                            for v in sorted(forms.values(), key=lambda v: -v['n'])},
                  'rows': [[recs[i]['pack'], recs[i]['key']] for i in idx]}
    multi = {g: v for g, v in inv.items() if len(v['forms']) > 1}
    OUTJ = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(E, 'inventory.json')
    json.dump({'records': recs, 'groups': inv}, open(OUTJ, 'w'), ensure_ascii=False, indent=0)
    with open(OUTJ[:-5] + '.tsv', 'w') as f:
        f.write('source_label\ten_label\trows\tforms(n)\tform\tcount\tpacks\n')
        for g, v in sorted(multi.items(), key=lambda x: -x[1]['n']):
            for j, (form, d) in enumerate(v['forms'].items()):
                f.write('\t'.join([g if j == 0 else '', v['en'] if j == 0 else '', str(v['n']) if j == 0 else '',
                                   str(len(v['forms'])) if j == 0 else '', form, str(d['n']),
                                   ','.join(f'{p}:{c}' for p, c in d['packs'].items())]) + '\n')
    print('records', len(recs), '| groups', len(inv), '| multi-form groups', len(multi),
          '| rows in multi-form groups', sum(v['n'] for v in multi.values()))


if __name__ == '__main__':
    main()
