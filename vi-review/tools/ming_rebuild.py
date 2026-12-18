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
os.remove(mp)
