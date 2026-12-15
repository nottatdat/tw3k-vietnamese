"""Install songyuanming_vi.pack into the game data folder and register it with the launcher (private, local only).
- refuses to run while the launcher or the game is running (pgrep);
- copies release/songyuanming_vi.pack + .png into data/ (existing files backed up as *.bak-<stamp>);
- adds a moddata entry (owned, inactive: the playset picker activates it) if missing;
- adds/updates the "Song-Yuan-Ming" playset in Launcher/playsets.json (backup first).
usage: python3 -I tools/install.py"""
import json, os, shutil, subprocess, sys, time
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data'
L = '/mnt/data/SteamLibrary/steamapps/compatdata/779340/pfx/drive_c/users/steamuser/AppData/Roaming/The Creative Assembly/Launcher'
PACK = 'songyuanming_vi.pack'
STAMP = time.strftime('%Y%m%d') + '-sym'
PLAYSET = {'name': 'Song-Yuan-Ming', 'mods': [
    'vi_fonts_fix.pack', PACK, 'nhoquyen_viethoa.pack', '!yuanmo_sym_core.pack', 'yuanmo_sym_assets.pack',
    '@bars_camera.pack', '@bars_dust.pack', 'levie_improveduiperformance.pack', 'nq_immediate_music.pack']}

r = subprocess.run(['pgrep', '-f', '-i', r'[L]auncher\.exe|[T]hree_kingdoms\.exe'], capture_output=True, text=True)
if r.stdout.strip():
    sys.exit('launcher or game is running: ' + r.stdout.strip().replace('\n', ' ') + ' -- not installing')
for f in (PACK, PACK.replace('.pack', '.png')):
    dst = os.path.join(GAME, f)
    if os.path.exists(dst): shutil.copy2(dst, dst + '.bak-' + STAMP)
    shutil.copyfile(os.path.join(W, 'release', f), dst + '.new'); os.replace(dst + '.new', dst)
    print('installed', dst, os.path.getsize(dst))
md = os.path.join(L, '20190104-moddata.dat')
d = json.load(open(md, encoding='utf-8'))
if not any(m['uuid'] == PACK for m in d):
    shutil.copy2(md, md + '.bak-' + STAMP)
    d.append({'uuid': PACK, 'order': max(m['order'] for m in d) + 1, 'active': False, 'game': 'threekingdoms',
              'packfile': 'S:/steamapps/common/Total War THREE KINGDOMS/data/' + PACK, 'name': PACK, 'short': '',
              'category': 'ui', 'owned': True})
    tmp = md + '.new'; json.dump(d, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False); os.replace(tmp, md)
    print('moddata entry added (inactive)')
else:
    print('moddata entry present')
ps = os.path.join(L, 'playsets.json')
p = json.load(open(ps, encoding='utf-8'))
shutil.copy2(ps, ps + '.bak-' + STAMP)
p['playsets'] = [x for x in p['playsets'] if x['name'] != PLAYSET['name']] + [PLAYSET]
tmp = ps + '.new'; json.dump(p, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, ps)
print('playset written:', PLAYSET['name'], PLAYSET['mods'])
have = {m['uuid'] for m in d}
print('not yet in moddata (appear after the launcher next starts):', [m for m in PLAYSET['mods'] if m not in have])
