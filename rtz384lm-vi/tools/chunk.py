"""Make translation chunks for strings not in the 3.0 TM. Each entry: id, ctx, zh, optional old (same loc key in
3.0: its zh + vi), optional tm (names/terms inside the string as translated before)."""
import sys, os, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
from common import HAN, lua_strings, loc_rows
from extract import skip_lua
OLD = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3808594996/!rtz_era_384.pack'
ECON = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3817729597/!0_rtz384_building_economy.pack'
u = json.load(open('uniq.json')); tm = json.load(open('tm384.json'))
old = {}
for P in (ECON, OLD):
    _, ents = pack.read_pack(P)
    for e in ents:
        if e[0].endswith('.loc'):
            for k, t, _ in pack.read_loc(pack.get(P, e)):
                if t in tm and k not in old: old[k] = t
ctx = {}
for f in sorted(glob.glob('src/main/text/**/*.loc', recursive=True)):
    for k, t, _ in loc_rows(f):
        if HAN.search(t): ctx.setdefault(t, k)
for f in sorted(glob.glob('src/main/script/**/*.lua', recursive=True)):
    d = open(f, encoding='utf8').read()
    for m, s in lua_strings(d):
        if s not in ctx:
            ls = d.rfind('\n', 0, m.start()) + 1
            ctx[s] = os.path.basename(f) + ': ' + d[ls:m.start()].strip()[-80:]
terms = sorted((k for k in tm if 2 <= len(k) <= 6 and re.fullmatch('[一-鿿]+', k)), key=len, reverse=True)
first = {}
for k in terms: first.setdefault(k[0], []).append(k)
def hints(s):
    out = {}; i = 0
    while i < len(s) and len(out) < 10:
        for k in first.get(s[i], ()):
            if s.startswith(k, i): out[k] = tm[k]; i += len(k) - 1; break
        i += 1
    return out
done = set()
for f in glob.glob('out/c*.json'): done.update(int(k) for k in json.load(open(f)))
todo = [i for i, s in enumerate(u) if s not in tm and i not in done]
entries = []
for i in todo:
    s = u[i]; c = ctx.get(s, ''); e = {'id': i, 'ctx': c, 'zh': s}
    if c in old and old[c] != s: e['old'] = {'zh': old[c], 'vi': tm[old[c]]}
    h = hints(s)
    if h and len(s) > 6: e['tm'] = h
    entries.append(e)
os.makedirs('chunks', exist_ok=True)
# new chunks are numbered after the existing ones (out/c*.json keep their names)
LIM = 7000; cur = []; size = 0
n = max([int(os.path.basename(f)[1:4]) for f in glob.glob('chunks/c*.json')] + [-1]) + 1
def flush():
    global cur, size, n
    if cur: json.dump(cur, open(f'chunks/c{n:03d}.json', 'w'), ensure_ascii=False, indent=0); n += 1
    cur = []; size = 0
for e in entries:
    w = len(e['zh']) + (len(e['old']['zh']) // 3 if 'old' in e else 0)
    if size + w > LIM or len(cur) >= 300: flush()
    cur.append(e); size += w
flush()
print('new strings', len(entries), 'with old-key hint', sum('old' in e for e in entries), 'chunks', n)
