"""Export the shipped translations as TSV string tables: file, key, original text, Vietnamese.
Reads our released packs and, for each loc file in them, the same-path loc file of the original mod (Steam Workshop
folder). Only rows whose text we changed are written. Lua script strings are not included (they live in the mods'
script files). usage: python3 -I export_tables.py [workshop_dir]"""
import os, sys, glob, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'hx25-vi', 'tools'))
import pack
PG = os.path.dirname(HERE)
WS = sys.argv[1] if len(sys.argv) > 1 else '/mnt/data/SteamLibrary/steamapps/workshop/content/779340'
# project -> (our released packs, original mod Workshop ids in priority order)
PROJECTS = {
    '307bc': (['rtz307-vi-release/upload/content_main/rtz307bc_vi.pack'], ['3850414119']),
    '384': (['rtz384-vi-release/upload/content_main/rtz384_vi.pack', 'rtz384-vi-release/upload/content_economy/rtz384_econ_vi.pack'], ['3808594996', '3817729597']),
    '384-4.0': (['rtz384lm-vi-release/upload/content_main/rtz384_40_vi.pack'], ['3852748937']),
    'ming1644': (['ming1644-vi-release/upload/content_main/ming1644_vi.pack', 'ming1644-vi-release/upload/content_taizi/ming1644_taizi_vi.pack',
                  'ming1644-battle-vi-release/upload/content_main/ming1644_battle_vi.pack'],
                 ['3817018670', '3824389255', '3829329876', '3832549128', '3832616476', '3829202140']),
    'shaosong1127': (['hx25-vi-release/upload/content_1127/shaosong1127_vi.pack'], ['3852255551', '3852251645', '3852244125']),
    'yuanmo1360': (['hx25-vi-release/upload/content_1360/yuanmo1360_vi.pack'], ['3852248656', '3852245165', '3852244125']),
    '190e': (['190e-vi-release/upload/content_main/190e_vi.pack'], ['2875547086']),
    'butian207-280': (['butian-vi-release/upload/content_main/butian_vi.pack'], ['3824875707', '3824875585']),
}
OURS = {'3833295543', '3833295601', '3838475242', '3834136669', '3834136758', '3853956389', '3856348462', '3856348527',
        '3856348622', '3856348696', '3856578410', '3858273204', '3858287453', '2443361017', '3832174137'}   # + NQ Việt Hóa and the Ming English patch
def esc(s): return s.replace('\\', '\\\\').replace('\t', '\\t').replace('\n', '\\n').replace('\r', '')
_idx = {}
def index(pk):
    if pk not in _idx: _idx[pk] = {e[0].lower(): e for e in pack.read_pack(pk)[1]}
    return _idx[pk]
others = sorted(p for p in glob.glob(f'{WS}/*/*.pack') if os.path.basename(os.path.dirname(p)) not in OURS)
os.makedirs(os.path.join(HERE, 'translations'), exist_ok=True)
for proj, (ours, mods) in PROJECTS.items():
    cands = [p for m in mods for p in sorted(glob.glob(f'{WS}/{m}/*.pack'))] + others
    out, nofile = [], []
    for op in ours:
        op = os.path.join(PG, op)
        for e in pack.read_pack(op)[1]:
            name = e[0]
            if not name.lower().endswith('.loc') or re.match(r'!+vi_', os.path.basename(name.replace('\\', '/'))): continue  # hedge copies
            vi = pack.read_loc(pack.get(op, e))
            src = None
            for c in cands:
                ce = index(c).get(name.lower())
                if ce: src = dict((k, t) for k, t, *_ in pack.read_loc(pack.get(c, ce))); break
            if src is None: nofile.append(name); src = {}
            for k, t, *_ in vi:
                if src.get(k) != t: out.append('\t'.join(map(esc, (name.replace('\\', '/'), k, src.get(k, ''), t))))
    with open(os.path.join(HERE, 'translations', proj + '.tsv'), 'w', encoding='utf-8') as f:
        f.write('file\tkey\toriginal\tvietnamese\n' + '\n'.join(out) + '\n')
    print(proj, len(out), 'rows', '| loc files without an original:', len(nofile))
