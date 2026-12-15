"""Build 190e_vi.pack.  usage: build.py [out.pack]
Every loc file of the playset's content packs is re-emitted (same path, so this pack overrides it when placed
above) plus one priority hedge copy text\\!!!!...vi_190e.loc. Rows: names -> names_vi, mod text -> out/c*.json
(validated, else English kept and listed in flagged.json), vanilla text the mods ship -> NQ, fixes.json wins."""
import sys, os, json, glob, re, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack
OUT = sys.argv[1] if len(sys.argv) > 1 else 'release/190e_vi.pack'
u = json.load(open('uniq.json')); info = json.load(open('info.json'))
tm = json.load(open('tm.json')); van_nq = json.load(open('van_nq.json'))
names = json.load(open('names.json')); nvi = json.load(open('names_vi.json'))
fixes = json.load(open('fixes.json')) if os.path.exists('fixes.json') else {}
tr = {}
for f in sorted(glob.glob('out/c*.json')):
    for k, v in json.load(open(f)).items(): tr[u[int(k)]] = unicodedata.normalize('NFC', v)
TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|%[+-]?[a-zA-Z0-9%]|\\n|\n|\\t|[0-9]+')
def sig(s): return collections.Counter(t.lower() for t in TAG.findall(s))
def ok(en, vi):
    if not vi.strip() and en.strip(): return 'empty'
    if re.search('[㐀-鿿]', vi): return 'han'
    a, b = sig(en), sig(vi)
    if a != b: return 'tags ' + str(dict((a - b) + (b - a)))[:80]
    if vi == en and len(re.findall(r'\b[a-z]{3,}\b', en)) >= 3: return 'untranslated'
    return None
flagged = {}
# plain-Vietnamese restyle + consistency pass (../vi-review/tools/finalize.py) and vanilla rows NQ never translated
_FINAL = os.path.join('..', 'vi-review', 'final', '190e.json')
FINAL = json.load(open(_FINAL)) if os.path.exists(_FINAL) else {}
_GAP = os.path.join('..', 'vi-review', 'gap', '190e.out.json')
GAP = {}
if os.path.exists(_GAP):
    _g = json.load(open(_GAP)); _i = json.load(open(os.path.join('..', 'vi-review', 'gap', '190e.json')))
    GAP = {e['en']: _g[e['id']] for e in _i if e['id'] in _g and _g[e['id']] != e['en']}
def text(k, en):
    if k.startswith('names_name_') and k in names:
        n = names[k]; return nvi.get(n[1].replace('\u200c', '') or n[0], en)
    if en in fixes: return fixes[en]
    if k in van_nq: return van_nq[k]
    if en in tm: return tm[en]
    if en in GAP: return GAP[en]
    vi = FINAL.get(en, tr.get(en))
    if vi is None: return en
    # agents sometimes swap literal backslash-n and real line breaks: follow the source's form
    if '\\n' in en and '\n' not in en: vi = vi.replace('\n', '\\n')
    elif '\n' in en and '\\n' not in en: vi = vi.replace('\\n', '\n')
    why = ok(en, vi)
    if why: flagged[en] = {'why': why, 'vi': vi, 'ctx': k}; return en
    return vi
locs = json.load(open('locs.json'))
files, allrows, seen = [], [], set()
stat = collections.Counter()
for path in sorted(locs):
    rows = []
    for k, en, tt in locs[path]:
        v = text(k, en); rows.append((k, v, tt)); stat['vi' if v != en else 'en'] += 1
        if k not in seen: seen.add(k); allrows.append((k, v, tt))
    files.append((path, pack.write_loc(rows)))
files.append(('text\\' + '!' * 20 + 'vi_190e.loc', pack.write_loc(allrows)))
# Lu Bu debate: its lines are copies of vanilla opinion-topic texts -> NQ wording (NQ wraps quotes in 「」)
rev = json.load(open('rev.json'))
LUA = 'script/campaign/mod/ironic_lu_bu_jrpg_debate.lua'
d = open('src/190e/' + LUA, encoding='utf8').read()
a = d.index('ironic_lu_bu_jrpg_debate.topics'); b = d.index('\n}\n', a)
def lua_sub(m):
    t = m.group(2); v = rev.get(t) or rev.get('"' + t + '"')
    if not v: stat['lua_en'] += 1; return m.group(0)
    stat['lua_vi'] += 1
    v = v.strip().strip('「」“”"').strip()
    return '%s="%s"' % (m.group(1), v.replace('\\', '\\\\').replace('"', '\\"'))
d = d[:a] + re.sub(r'(label|against|pro|con)="((?:[^"\\]|\\.)*)"', lua_sub, d[a:b]) + d[b:]
files.append((LUA.replace('/', '\\'), d.encode('utf8')))
# English UI text hardcoded in the mod's scripts (everything else in its Lua is debug logging)
LUA_UI = {'script/frontend/mod/newCampaignContent.lua': {'"Show New Content"': '"XEM NỘI DUNG MỚI"'}}
for path, reps in LUA_UI.items():
    d = open('src/190e/' + path, encoding='utf8').read()
    for a, b in reps.items():
        assert a in d, (path, a); d = d.replace(a, b); stat['lua_ui'] += 1
    files.append((path.replace('/', '\\'), d.encode('utf8')))
os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)
pack.write_pack(OUT, files)
json.dump(flagged, open('flagged.json', 'w'), ensure_ascii=False, indent=1)
miss = sum(1 for s in u if s in info and s not in tr)
print(OUT, os.path.getsize(OUT), 'files', len(files), 'rows', dict(stat), 'flagged', len(flagged), 'untranslated uniq', miss)
