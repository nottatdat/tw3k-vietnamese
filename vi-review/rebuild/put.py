"""Copy a rebuilt file into place: backup the old one as <dst>.bak-20261218-rebuild (never overwritten), atomic replace.
Refuses to write into the game or Workshop folders while the launcher or the game runs.
usage: python3 -I put.py <src> <dst> [<src> <dst> ...]"""
import sys, os, shutil, subprocess
STAMP = os.environ.get('BAK_STAMP', '20261218-rebuild')
a = sys.argv[1:]
pairs = list(zip(a[::2], a[1::2]))
if any('/steamapps/' in d for _, d in pairs):
    r = subprocess.run(['pgrep', '-f', '-i', r'[L]auncher\.exe|[T]hree_kingdoms\.exe'], capture_output=True, text=True)
    if r.stdout.strip(): sys.exit('launcher or game is running: ' + r.stdout.strip().replace('\n', ' ') + ' -- not installing')
for s, d in pairs:
    if os.path.isdir(d): d = os.path.join(d, os.path.basename(s))
    b = d + '.bak-' + STAMP
    if '/upload/content' in d:   # never leave backups inside a Workshop content folder (they would be uploaded)
        rel = d.split('/upload/')[0]; bd = os.path.join(rel, '_bak-' + STAMP, os.path.basename(os.path.dirname(d)))
        os.makedirs(bd, exist_ok=True); b = os.path.join(bd, os.path.basename(d))
    if os.path.exists(d) and not os.path.exists(b): shutil.copy2(d, b); print('backup', b)
    shutil.copyfile(s, d + '.new'); os.replace(d + '.new', d); print('put', d, os.path.getsize(d))
