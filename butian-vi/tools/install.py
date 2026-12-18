"""Install butian_vi.pack into the game data folder and register it with the launcher (private, local only).
- refuses to run while the launcher or the game is running (pgrep);
- copies release/butian_vi.pack into data/ (existing file backed up as *.bak-<date>-butian);
- adds a moddata entry (owned, inactive: the playset picker activates it) if missing (backup first);
- adds/updates the "207-280" playset in Launcher/playsets.json (backup first); does not make it active.
usage: python3 -I tools/install.py"""
import json, os, shutil, subprocess, sys, time
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data'
L = '/mnt/data/SteamLibrary/steamapps/compatdata/779340/pfx/drive_c/users/steamuser/AppData/Roaming/The Creative Assembly/Launcher'
PACK = 'butian_vi.pack'
STAMP = os.environ.get('BAK_STAMP') or time.strftime('%Y%m%d') + '-butian'   # BAK_STAMP=20261218-rebuild etc.
def bak(path):   # never overwrite an earlier backup of the same name
    if os.path.exists(path) and not os.path.exists(path + '.bak-' + STAMP): shutil.copy2(path, path + '.bak-' + STAMP)
NQ = {'pack': 'nhoquyen_viethoa.pack', 'workshop': '2443361017', 'title': 'NQ: Việt Hóa - Vietnamese Translate Pack - Made by Nhỏ Quyên - ver 5.1.0 (Full 1.7.2)'}
EXTRAS = [{'pack': '@bars_camera.pack', 'workshop': '1775523368', 'title': 'Enhanced Battle Camera'},
          {'pack': '@bars_dust.pack', 'workshop': '1776071956', 'title': 'Enhanced Dust Particles'},
          {'pack': 'levie_improveduiperformance.pack', 'workshop': '2804293305', 'title': 'Improved Campaign Map Performance'},
          {'pack': 'nq_immediate_music.pack', 'workshop': '3838177148', 'title': '史诗音乐BGM修复版'}]
PLAYSET = {'name': '207-280', 'mods': [
    {'pack': 'vi_fonts_fix.pack'},
    {'pack': PACK, 'title': 'Huyết chiến Xích Bích (207) & Quần anh hội tụ (280) - Việt hóa'},
    {'pack': 'zz_lt_sanguo_juben.pack', 'workshop': '3824875707', 'title': '补天 | New Start Dates: 207 Red Cliffs + 280 All-Stars'},
    {'pack': '!!lt_sanguo_juben_audio.pack', 'workshop': '3824875585', 'title': '补天 | Voice pack'},
    NQ] + EXTRAS}

r = subprocess.run(['pgrep', '-f', '-i', r'[L]auncher\.exe|[T]hree_kingdoms\.exe'], capture_output=True, text=True)
if r.stdout.strip():
    sys.exit('launcher or game is running: ' + r.stdout.strip().replace('\n', ' ') + ' -- not installing')
dst = os.path.join(GAME, PACK)
bak(dst)
shutil.copyfile(os.path.join(W, 'release', PACK), dst + '.new'); os.replace(dst + '.new', dst)
print('installed', dst, os.path.getsize(dst))
md = os.path.join(L, '20190104-moddata.dat')
d = json.load(open(md, encoding='utf-8'))
if not any(m['uuid'] == PACK for m in d):
    bak(md)
    d.append({'uuid': PACK, 'order': max(m['order'] for m in d) + 1, 'active': False, 'game': 'threekingdoms',
              'packfile': 'S:/steamapps/common/Total War THREE KINGDOMS/data/' + PACK, 'name': PLAYSET['mods'][1]['title'],
              'short': '', 'category': 'ui', 'owned': True})
    tmp = md + '.new'; json.dump(d, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False); os.replace(tmp, md)
    print('moddata entry added (inactive)')
else:
    print('moddata entry present')
ps = os.path.join(L, 'playsets.json')
p = json.load(open(ps, encoding='utf-8'))
bak(ps)
p['playsets'] = [x for x in p['playsets'] if x['name'] != PLAYSET['name']] + [PLAYSET]
tmp = ps + '.new'; json.dump(p, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); os.replace(tmp, ps)
print('playset written:', PLAYSET['name'], [m['pack'] for m in PLAYSET['mods']], '| active playset stays', p.get('active'))
have = {m['uuid'] for m in d}
print('not yet in moddata (appear after the launcher next starts):', [m['pack'] for m in PLAYSET['mods'] if m['pack'] not in have])
