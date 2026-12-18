"""Local test build: release/butian_vi.pack + translated card PNGs from cards/out/ -> cards/stage/butian_vi.pack,
then install it into the game's data folder (backup *.bak-<date>-cards first). Refuses while the game/launcher runs.
The release pack itself is not changed. usage: python3 -I tools/add_cards.py [--no-install]"""
import os, sys, shutil, subprocess, time
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(W, 'tools'))
import pack
SRC = os.path.join(W, 'release', 'butian_vi.pack'); OUT = os.path.join(W, 'cards', 'out')
STAGE = os.path.join(W, 'cards', 'stage', 'butian_vi.pack')
GAME = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/butian_vi.pack'
typ, ents = pack.read_pack(SRC)
files = {e[0]: pack.get(SRC, e) for e in ents}
n = 0
for root, _, fs in os.walk(OUT):
    for f in fs:
        if not f.lower().endswith('.png'): continue
        p = os.path.join(root, f); name = os.path.relpath(p, OUT).replace('/', '\\')
        files[name] = open(p, 'rb').read(); n += 1
os.makedirs(os.path.dirname(STAGE), exist_ok=True)
pack.write_pack(STAGE, list(files.items()), typ)
chk = {e[0] for e in pack.read_pack(STAGE)[1]}
assert len(chk) == len(files), 'entry count mismatch'
print(f'staged {STAGE}: {len(files)} files, {n} cards, {os.path.getsize(STAGE)/1e6:.1f} MB')
if '--no-install' in sys.argv: sys.exit()
r = subprocess.run(['pgrep', '-f', '-i', r'[L]auncher\.exe|[T]hree_kingdoms\.exe'], capture_output=True, text=True)
if r.stdout.strip(): sys.exit('launcher or game is running -- not installing')
bak = GAME + '.bak-' + time.strftime('%Y%m%d') + '-cards'
if not os.path.exists(bak): shutil.copy2(GAME, bak)
shutil.copy2(STAGE, GAME + '.tmp'); os.replace(GAME + '.tmp', GAME)
print('installed', GAME, '(backup', os.path.basename(bak) + ')')
