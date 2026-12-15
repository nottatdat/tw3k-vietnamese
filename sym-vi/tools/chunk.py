"""Make translation chunks.  usage: chunk.py names | rest
names: proper-noun tables (names_name, regions, provinces, factions, faction groups, campaign names) -> chunks/n*.json
rest : everything not in TM or names output -> chunks/c*.json, with tm hints (TM + names output) for 2-8 char terms"""
import sys, os, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HAN, lua_strings_all, loc_rows
mode = sys.argv[1]
u = json.load(open('uniq.json'))
LIVE = {k for k, v in json.load(open('where.json')).items() if v}   # stale ids (no longer extracted) are not sent
tm = {}
tm.update(json.load(open('tm.json')))   # layered: base < 384 < ming < hx25 (tools/tm_build.py)
names_out = {}
for f in sorted(glob.glob('out/n*.json')):
    for k, v in json.load(open(f)).items(): names_out[u[int(k)]] = v
NAME_KEYS = ('names_name_', 'regions_onscreen_', 'provinces_onscreen_', 'factions_screen_name_', 'faction_groups_',
             'campaigns_onscreen_', 'campaign_map_')
ctx, is_name = {}, set()
for camp in ('main',):
    for f in sorted(glob.glob(f'src/{camp}/text/**/*.loc', recursive=True)):
        for k, t, _ in loc_rows(f):
            if HAN.search(t):
                ctx.setdefault(t, k)
                if k.startswith(NAME_KEYS): is_name.add(t)
    for f in sorted(glob.glob(f'src/{camp}/script/**/*.lua', recursive=True)):
        d = open(f, encoding='utf8').read()
        for L, s in lua_strings_all(d):
            if s not in ctx:
                ls = d.rfind('\n', 0, L.start()) + 1
                ctx[s] = os.path.basename(f) + ': ' + d[ls:L.start()].strip()[-80:]
    for f in sorted(glob.glob(f'src/{camp}/ui/**/*.xml', recursive=True)):
        for s in re.findall(r'\btext="([^"]*)"', open(f, encoding='utf8').read()):
            ctx.setdefault(s, os.path.basename(f) + ': twui text label')
GL = json.load(open('glossary.json'))   # lead decisions + hx25 name fixes: win over TM
# hint precedence (names): GL (lead + vi-review names_lead/names_fix) > our names output > hx25 > bench glossaries > other TM
HX = json.load(open('tm_hx25.json')); BENCH = json.load(open('bench_names.json'))
known = {k: v for k, v in tm.items() if k not in HX}; known.update(BENCH); known.update(HX); known.update(names_out); known.update(GL)
for k in ('重光',): known.pop(k, None)   # TM name rows that are common words in this mod's prose
terms = sorted((k for k in known if (2 <= len(k) <= 8 or k in GL) and re.fullmatch('[一-鿿·]+', k)), key=len, reverse=True)
first = {}
for k in terms: first.setdefault(k[0], []).append(k)
def hints(s):
    out = {}; i = 0
    while i < len(s) and len(out) < 12:
        for k in first.get(s[i], ()):
            if s.startswith(k, i): out[k] = known[k]; i += len(k) - 1; break
        i += 1
    return out
if mode == 'names':
    todo = [i for i, s in enumerate(u) if s in is_name and s not in tm and s not in GL]; prefix = 'n'; LIM, CAP = 6000, 700
else:
    todo = [i for i, s in enumerate(u) if s in LIVE and s not in tm and s not in names_out and s not in GL]; prefix = 'c'; LIM, CAP = 12000, 300
entries = []
for i in todo:
    s = u[i]; e = {'id': i, 'ctx': ctx.get(s, ''), 'zh': s}
    h = hints(s)
    if mode == 'names': h = {k: v for k, v in h.items() if k in GL and k != s}
    if h and len(s) > 2: e['tm'] = h
    entries.append(e)
if mode != 'names':  # keep related strings together: sort by context (loc table / lua file), then id
    entries.sort(key=lambda e: (e['ctx'].split(':')[0].rsplit('_', 1)[0] if ':' in e['ctx'] else '_'.join(e['ctx'].split('_')[:2]), e['id']))
os.makedirs('chunks', exist_ok=True)
OUTDIR = os.environ.get('CHUNK_OUT', 'chunks'); os.makedirs(OUTDIR, exist_ok=True)
for f in glob.glob(f'{OUTDIR}/{prefix}*.json'): os.remove(f)
cur, size, n = [], 0, 0
def flush():
    global cur, size, n
    if cur: json.dump(cur, open(f'{OUTDIR}/{prefix}{n:03d}.json', 'w'), ensure_ascii=False, indent=0); n += 1
    cur, size = [], 0
for e in entries:
    w = len(e['zh']) + 4
    if size + w > LIM or len(cur) >= CAP: flush()
    cur.append(e); size += w
flush()
print(mode, 'entries', len(entries), 'chars', sum(len(e['zh']) for e in entries), 'chunks', n, '| TM exact hits', sum(1 for s in u if s in tm))
