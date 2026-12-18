"""Make translation chunks.  usage: chunk.py names | rest | r
names: proper-noun tables (names_name, factions, cosmetic overrides, frontend leaders, campaign names) -> chunks/n*.json
rest : everything not in TM / canon / glossary / names output -> chunks/c*.json, with tm hints for 2-8 char terms
hint precedence: glossary.json (lead) > vi-review/nq/canon_names.json (vanilla names, our spellings) > names output
                 > TM name/term rows (base NQ < 384), with our surname rules applied"""
import sys, os, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HAN, lua_strings_all, loc_rows
from names_rules import fix_names, CANON
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(W)
mode = sys.argv[1]
u = json.load(open('uniq.json')); where = json.load(open('where.json'))
tm = json.load(open('tm.json')); layer = json.load(open('tm_layer.json'))
GL = json.load(open('glossary.json'))
names_out = {}
for f in sorted(glob.glob('out/n*.json')):
    for k, v in json.load(open(f)).items(): names_out[u[int(k)]] = v
NAME_KEYS = ('names_name_', 'regions_onscreen_', 'provinces_onscreen_', 'factions_screen_name_', 'faction_groups_',
             'campaign_group_faction_cosmetic_overrides_name_', 'frontend_faction_leaders_localised_name_',
             'campaigns_onscreen_name_', 'campaign_map_playable_areas_onscreen_name_')
ctx, is_name = {}, set()
for f in sorted(glob.glob('src/main/text/**/*.loc', recursive=True)):
    for k, t, _ in loc_rows(f):
        if HAN.search(t):
            ctx.setdefault(t, k)
            if k.startswith(NAME_KEYS) or re.match(r'lt_\w+_factions_screen_name_', k): is_name.add(t)
for f in sorted(glob.glob('src/main/script/**/*.lua', recursive=True)):
    d = open(f, encoding='utf8').read()
    for L, s in lua_strings_all(d):
        if s not in ctx:
            ls = d.rfind('\n', 0, L.start()) + 1
            ctx[s] = os.path.basename(f) + ': ' + d[ls:L.start()].strip()[-80:]
for f in sorted(glob.glob('src/main/ui/**/*.xml', recursive=True)):
    for s in re.findall(r'\btext="([^"]*)"', open(f, encoding='utf8').read()):
        ctx.setdefault(s, os.path.basename(f) + ': twui text label (button)')
def exact(s):   # strings the build fills without an agent
    return s in GL or (len(s) >= 2 and s in CANON) or s in tm
known = {}
for k, v in tm.items():
    if 2 <= len(k) <= 8 and re.fullmatch('[一-鿿·]+', k): known[k] = fix_names(k, v)
known.update(names_out)
known.update({k: v for k, v in CANON.items() if len(k) >= 2})
known.update(GL)
UPS = 'A-ZĐÂĂÊÔƠƯÁÀẢÃẠẤẦẨẪẬẮẰẲẴẶÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ'
for k, v in list(known.items()):   # NQ heading rows in ALL CAPS -> Title Case
    if re.fullmatch('[%s ]{3,}' % UPS, v): known[k] = ' '.join(x[:1] + x[1:].lower() for x in v.split())
terms = sorted((k for k in known if 2 <= len(k) <= 8 and re.fullmatch('[一-鿿·]+', k)), key=len, reverse=True)
first = {}
for k in terms: first.setdefault(k[0], []).append(k)
def hints(s):
    out = {}; i = 0
    while i < len(s) and len(out) < 14:
        for k in first.get(s[i], ()):
            if s.startswith(k, i): out[k] = known[k]; i += len(k) - 1; break
        i += 1
    return out
if mode == 'names':
    todo = [i for i, s in enumerate(u) if s in is_name and not exact(s)]; prefix = 'n'; LIM, CAP = 6000, 700
elif mode == 'r':   # leftovers: needed now but in no existing c/n chunk (e.g. rows dropped from TM later)
    have = {e['id'] for f in glob.glob('chunks/[cn]*.json') for e in json.load(open(f))}
    todo = [i for i, s in enumerate(u) if not exact(s) and s not in names_out and i not in have]; prefix = 'r'; LIM, CAP = 12000, 800
else:
    todo = [i for i, s in enumerate(u) if not exact(s) and s not in names_out and s not in is_name]; prefix = 'c'; LIM, CAP = 12000, 800
entries = []
for i in todo:
    s = u[i]; e = {'id': i, 'ctx': ctx.get(s, ''), 'zh': s}
    h = hints(s)
    if mode == 'names': h = {k: v for k, v in h.items() if k != s}
    if h and len(s) > 2: e['tm'] = h
    entries.append(e)
def grp(e):
    c = e['ctx']
    if ':' in c: return c.split(':')[0]
    return re.sub(r'_(lt|bf\d+|ltv|ltvic)_.*$', '', c)
if mode != 'names':  # keep related strings together: loc table / lua file, then source order
    entries.sort(key=lambda e: (where[u[e['id']]][0], grp(e), e['id']))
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
print(mode, 'entries', len(entries), 'chars', sum(len(e['zh']) for e in entries), 'chunks', n,
      '| exact (TM/canon/glossary)', sum(1 for s in u if exact(s)))
