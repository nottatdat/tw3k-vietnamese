"""Rebuild the Ming 1644 packs (main, Taizi, Battle) from their pre-restyle copies (backup_20261215/release, the last
packs built by the lost Ming tooling): final/ming.json {old vi: new vi} (finalize.py: restyle, names, NQ review, terms)
merged with ming_handfix.json (__sub__ regexes, __key__ rows), applied by tools/patch_pack.py.
usage: python3 -I tools/ming_rebuild.py <out_dir>"""
import json, os, sys, subprocess, tempfile
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
m = json.load(open(f'{W}/final/ming.json'))
h = json.load(open(f'{W}/ming_handfix.json'))
for k, v in h.items():
    if k.startswith('__'): m[k] = v
    else: m[k] = v
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
    json.dump(m, f, ensure_ascii=False); mp = f.name
for p in ('ming1644_vi.pack', 'ming1644_taizi_vi.pack', 'ming1644_battle_vi.pack'):
    r = subprocess.run([sys.executable, '-I', f'{W}/tools/patch_pack.py', f'{W}/backup_20261215/release/{p}', os.path.join(out, p), mp],
                       capture_output=True, text=True)
    print(p, r.stdout.strip()[-300:], r.stderr.strip()[-300:])
    # effect wording layer (vi-review/effects): one form per effect label, by the mods' Chinese source
    WS = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/'
    MODS = [WS + '3832549128/1644zhandouhuopijianrong.pack', WS + '3829202140/1644qiangpaoyouhua.pack',
            WS + '3829329876/!!!!ming_submod_units_update1_v12.pack', WS + '3824389255/!ming1644_taizi.pack', WS + '3817018670/ming1644.pack']
    r = subprocess.run([sys.executable, '-I', f'{W}/effects/tools/efx_pack.py', os.path.join(out, p), 'zh'] + [x for x in MODS if os.path.exists(x)],
                       capture_output=True, text=True)
    print(' ', r.stdout.strip()[-200:], r.stderr.strip()[-300:])
os.remove(mp)
