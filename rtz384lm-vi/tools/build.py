"""Build rtz384_40_vi.pack: 3.0 TM (tm384.json) for known strings + out/c*.json for new ones.
usage: python3 -I tools/build.py <out.pack> [--no-fonts]"""
import re, json, os, sys, glob, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack

# effect wording layer: one form per effect label (../vi-review/effects/efx.py + effect_forms.json)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'vi-review', 'effects')); import efx
from common import HAN, lua_strings
from extract import skip_lua

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PACK = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3833295543/ming1644_vi.pack'
OUT = os.path.abspath(sys.argv[1]); fonts = '--no-fonts' not in sys.argv
os.chdir(W)
texts = json.load(open('uniq.json')); idx = {s: i for i, s in enumerate(texts)}
tm = json.load(open('tm384.json'))
tr = {i: tm[s] for i, s in enumerate(texts) if s in tm}; from_tm = set(tr)
for f in sorted(glob.glob('out/c*.json')):
    for k, v in json.load(open(f)).items(): tr[int(k)] = v
if os.path.exists('fixes.json'):
    for zh, vi in json.load(open('fixes.json')).items():
        if zh in idx: tr[idx[zh]] = vi
# plain-Vietnamese restyle + consistency pass (computed in ../vi-review, tools/finalize.py): {source: vi}
_FINAL = os.path.join(W, '..', 'vi-review', 'final', '384.json')
FINAL = json.load(open(_FINAL)) if os.path.exists(_FINAL) else {}
for _i, _s in enumerate(texts):
    if _s in FINAL and _i in tr: tr[_i] = FINAL[_s]
print('restyle overrides applied:', sum(1 for _s in texts if _s in FINAL))

for k in list(tr):
    v = unicodedata.normalize('NFC', tr[k]); src = texts[k]
    if '\n' in src and '\\n' not in src: v = v.replace('\\n', '\n')
    tr[k] = v
# effect lines inside other texts (faction traits, Lua tooltips): one form per effect label (efx inline rules)
for _i in list(tr): tr[_i] = efx.fix_text(tr[_i], texts[_i])
TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9]')
NUM = re.compile(r'\d+')
bad = {}
for i, v in tr.items():
    s = texts[i]
    if sorted(TAG.findall(s)) != sorted(TAG.findall(v)): bad[i] = 'tags'
    elif HAN.search(v): bad[i] = 'han-left'
    elif collections.Counter(NUM.findall(s)) - collections.Counter(NUM.findall(v)): bad[i] = 'numbers'
missing = [i for i in range(len(texts)) if i not in tr]
print('translated', len(tr), 'of', len(texts), '(TM', len(from_tm), ') | missing', len(missing), '| flagged (kept zh)', len(bad),
      dict(collections.Counter(bad.values())), '| flagged from TM', len(set(bad) & from_tm))
json.dump({str(i): [r, texts[i], tr[i]] for i, r in bad.items()}, open('flagged.json', 'w'), ensure_ascii=False, indent=1)
json.dump([texts[i] for i in missing], open('missing.json', 'w'), ensure_ascii=False, indent=0)

left = 0
def sub(s):
    global left
    i = idx.get(s)
    if i is None or i not in tr or i in bad: left += 1; return s
    return tr[i]

# "第 " .. n .. " 回合…" (turn n): the head fragment becomes "lượt ", the tail loses its own 回合.
ORD_REST = {'': '', '：': ': ', '）': ')', '）。': ').', '起': ' trở đi', '为止每回合再看。': ', mỗi lượt sẽ xét lại.',
            '可再用。': ' mới dùng lại được.', '可更换国策': ' có thể đổi quốc sách', '可再背盟': ' có thể bội minh trở lại'}
ORD = re.compile(r'("(?:[^"\\\n]|\\.)*第 ")(\s*\.\.\s*[^"\n]+?\s*\.\.\s*)" 回合([^"\n]*)"')
ORD_COUNT = 0; ORD_SKIP = []
def ordinal_fix(d):
    global ORD_COUNT
    def r(m):
        global ORD_COUNT
        if m.group(3) not in ORD_REST: ORD_SKIP.append(m.group(0)[:80]); return m.group(0)
        head = '"lượt "' if m.group(1) == '"第 "' else m.group(1)
        ORD_COUNT += 1
        return head + m.group(2) + '"' + ORD_REST[m.group(3)] + '"'
    d = ORD.sub(r, d)
    old = '(ev.last > ev.turn and ("–" .. ev.last) or "") .. " 回合"'
    if old in d: d = d.replace(old, '(ev.last > ev.turn and ("–" .. ev.last) or "")'); ORD_COUNT += 1
    return d

VI_WRAP = open(os.path.join(W, 'tools', 'vi_wrap.lua'), encoding='utf8').read()
WRAP_HEADS = {'function kit.wrap(text, width)': '', 'local function wrap(text, width)': '',
              'local function wrap(s, limit)': '\tlocal text, width = s, limit;\n'}
WRAP_COUNT = 0
def wrap_fix(d, path):
    global WRAP_COUNT
    for head, pro in WRAP_HEADS.items():
        i = d.find('\n' + head + '\n')
        if i < 0: continue
        if 'codex' in path and head == 'local function wrap(text, width)': continue   # per-paragraph caller of kit.wrap
        j = d.index('\nend;\n', i)
        d = d[:i] + '\n' + head + '\n' + pro + VI_WRAP + d[j:]; WRAP_COUNT += 1
    return d

# character names are built as surname .. forename (no space: right for Chinese, "PhùKiên" in Vietnamese).
# All uses are display/log strings, so join with a space and trim.
NAME1 = re.compile(r'\(effect\.get_localised_string\((\w+):get_surname\(\)\) or ""\) \.\. \(effect\.get_localised_string\(\1:get_forename\(\)\) or ""\)')
NAME2 = re.compile(r'effect\.get_localised_string\((\w+):get_surname\(\)\) \.\. effect\.get_localised_string\(\1:get_forename\(\)\)')
NAME_COUNT = 0
def name_fix(d):
    global NAME_COUNT
    d, a = NAME1.subn(lambda m: '(string.gsub((effect.get_localised_string(%s:get_surname()) or "") .. " " .. '
                      '(effect.get_localised_string(%s:get_forename()) or ""), "^%%s*(.-)%%s*$", "%%1"))' % (m.group(1), m.group(1)), d)
    d, b = NAME2.subn(lambda m: 'effect.get_localised_string(%s:get_surname()) .. " " .. effect.get_localised_string(%s:get_forename())'
                      % (m.group(1), m.group(1)), d)
    NAME_COUNT += a + b
    return d

def lua(path):
    d = name_fix(ordinal_fix(open(path, encoding='utf8').read()))
    repl = {}
    for m, s in lua_strings(d):
        if skip_lua(s): continue
        v = sub(s); repl[m.start()] = (m.end(), '"' + v.replace('\\"', '"').replace('"', '\\"') + '"')
    out = []; pos = 0
    for st in sorted(repl):
        en, r = repl[st]; out.append(d[pos:st]); out.append(r); pos = en
    out.append(d[pos:]); d = ''.join(out)
    return wrap_fix(d, path).encode('utf8')

# keep the mod's own path spelling (4.0 uses forward slashes): same-path overrides then match byte for byte
MOD = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3852748937/!!rtz_era_384_40.pack'
_ORIG = {e[0].lower().replace('/', '\\'): e[0] for e in pack.read_pack(MOD)[1]}
def orig(rel): return _ORIG.get(rel.lower(), rel)
files = []; root = 'src/main'
for f in sorted(glob.glob(root + '/script/**/*.lua', recursive=True)):
    files.append((orig(os.path.relpath(f, root).replace('/', '\\')), lua(f)))
for f in sorted(glob.glob(root + '/text/**/*.loc', recursive=True)):
    rel = os.path.relpath(f, root).replace('/', '\\')
    rows = pack.read_loc(open(f, 'rb').read())
    data = pack.write_loc(efx.fix_rows([(k, sub(t) if HAN.search(t) else t, tt) for k, t, tt in rows], rows))
    files.append((orig(rel), data))
    # priority hedge: 20 '!' outranks every other loc (incl. NQ's text\000_*); the rest of the original path
    # (text\db\x -> db_x) follows so the mod's own file order is kept among the copies
    # both separator spellings (the mod itself uses '/', our earlier packs used '\\'): whichever way the game compares paths, one hedge wins
    for sep in ('\\', '/'):
        files.append(('text' + sep + '!' * 20 + 'vi_' + rel[len('text\\'):].replace('\\', '_'), data))
print('ordinal turn rewrites:', ORD_COUNT, 'skipped:', ORD_SKIP, '| wrap functions replaced:', WRAP_COUNT, '| name joins spaced:', NAME_COUNT)
if fonts:
    _, ents = pack.read_pack(FONT_PACK)
    cuf = [e for e in ents if e[0].endswith('.cuf')]; assert len(cuf) == 86
    files += [(e[0], pack.get(FONT_PACK, e)) for e in cuf]
pack.write_pack(OUT, files)
print('wrote', OUT, len(files), 'files; strings left in Chinese:', left)
