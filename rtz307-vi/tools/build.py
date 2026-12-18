"""Build rtz307bc_vi.pack from uniq.json + out/c*.json.
usage: python3 -I tools/build.py <out.pack> [--no-fonts]
"""
import re, json, os, sys, glob, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack

# effect wording layer: one form per effect label (../vi-review/effects/efx.py + effect_forms.json)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'vi-review', 'effects')); import efx
from common import HAN, lua_strings
from extract import skip_lua

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PACK = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3833295543/ming1644_vi.pack'
OUT = sys.argv[1]; fonts = '--no-fonts' not in sys.argv
os.chdir(W)
texts = json.load(open('uniq.json')); idx = {s: i for i, s in enumerate(texts)}
tr = {}
for f in sorted(glob.glob('out/c*.json')):  # later files (c037a...) override
    for k, v in json.load(open(f)).items(): tr[int(k)] = v

# relation labels in the codex family tree: the Lua patch below prints "<label> của <name>",
# so the "之X" suffixes become plain nouns
REL = {'之子': 'con trai', '之女': 'con gái', '之弟': 'em trai', '之兄': 'anh trai', '之妹': 'em gái',
       '之姊': 'chị gái', '之侄': 'cháu', '之叔': 'chú', '之孙': 'cháu', '之祖': 'ông', '之甥': 'cháu',
       '之舅': 'cậu', '之妻': 'vợ'}
FIX = dict(REL)
FIX.update(json.load(open('fixes.json')) if os.path.exists('fixes.json') else {})
FIXED = set()  # hand overrides may drop numbers on purpose (e.g. the 307 prefix)
for zh, vi in FIX.items():
    if zh in idx: tr[idx[zh]] = vi; FIXED.add(idx[zh])

# plain-Vietnamese restyle + consistency pass (computed in ../vi-review, tools/finalize.py): {source: vi}
_FINAL = os.path.join(W, '..', 'vi-review', 'final', '307.json')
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
    elif i not in FIXED and collections.Counter(NUM.findall(s)) - collections.Counter(NUM.findall(v)): bad[i] = 'numbers'
missing = [i for i in range(len(texts)) if i not in tr]
print('translated', len(tr), 'of', len(texts), '| missing', len(missing), '| flagged (kept zh)', len(bad),
      dict(collections.Counter(bad.values())))
json.dump({str(i): [r, texts[i], tr[i]] for i, r in bad.items()}, open('flagged.json', 'w'), ensure_ascii=False, indent=1)

left = 0
def sub(s):
    global left
    i = idx.get(s)
    if i is None or i not in tr or i in bad: left += 1; return s
    return tr[i]

# "第 " .. n .. " 回合…" (turn n): the fragment before the number already says "lượt", so the " 回合" after it
# must not add a second one. Rewrite those literals in the source before translating.
ORD_REST = {'': '', '：': ': ', '）': ')', '）。': ').', '起': ' trở đi', '为止每回合再看。': ', mỗi lượt sẽ xét lại.',
            '可再用。': ' mới dùng lại được.', '可更换国策': ' có thể đổi quốc sách', '可再背盟': ' có thể bội minh trở lại'}
ORD = re.compile(r'("(?:[^"\\\n]|\\.)*第 ")(\s*\.\.\s*[^"\n]+?\s*\.\.\s*)" 回合([^"\n]*)"')
def ordinal_fix(d):
    def r(m):
        head = '"lượt "' if m.group(1) == '"第 "' else m.group(1)
        assert m.group(3) in ORD_REST, ('ordinal remainder', m.group(3))
        return head + m.group(2) + '"' + ORD_REST[m.group(3)] + '"'
    d, n = ORD.subn(r, d)
    # events: " · 第 " .. ev.turn .. (range) .. " 回合"  (a quoted "–" inside, so the regex above skips it)
    old = '(ev.last > ev.turn and ("–" .. ev.last) or "") .. " 回合"'
    if old in d: d = d.replace(old, '(ev.last > ev.turn and ("–" .. ev.last) or "")'); n += 1
    return d, n
ORD_COUNT = 0

VI_WRAP = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vi_wrap.lua'), encoding='utf8').read()
WRAP_HEADS = {'function kit.wrap(text, width)': '', 'local function wrap(text, width)': '',
              'local function wrap(s, limit)': '\tlocal text, width = s, limit;\n'}
def wrap_fix(d, path):
    n = 0
    for head, pro in WRAP_HEADS.items():
        i = d.find('\n' + head + '\n')
        if i < 0: continue
        if 'codex.lua' in path and head == 'local function wrap(text, width)': continue   # codex wrap calls kit.wrap per paragraph
        j = d.index('\nend;\n', i)
        d = d[:i] + '\n' + head + '\n' + pro + VI_WRAP + d[j:]; n += 1
    return d, n
WRAP_COUNT = 0

def lua(path):
    global ORD_COUNT, WRAP_COUNT
    d = open(path, encoding='utf8').read()
    d, n = ordinal_fix(d); ORD_COUNT += n
    repl = {}
    for m, s in lua_strings(d):
        if skip_lua(s): continue
        v = sub(s); repl[m.start()] = (m.end(), '"' + v.replace('\\"', '"').replace('"', '\\"') + '"')
    out = []; pos = 0
    for st in sorted(repl):
        en, r = repl[st]; out.append(d[pos:st]); out.append(r); pos = en
    out.append(d[pos:]); d = ''.join(out)
    if path.endswith('rtz_era_307bc_codex.lua'):
        old = 'node_short(family, link[1]) .. (link[2] or "")'
        new = '((link[2] and link[2] ~= "") and (link[2] .. " của " .. node_short(family, link[1])) or node_short(family, link[1]))'
        assert d.count(old) == 1, 'codex patch anchor not found'
        d = d.replace(old, new)
    d, n = wrap_fix(d, path); WRAP_COUNT += n
    return d.encode('utf8')

files = []; root = 'src/main'
for f in sorted(glob.glob(root + '/script/**/*.lua', recursive=True)):
    files.append((os.path.relpath(f, root).replace('/', '\\'), lua(f)))
for f in sorted(glob.glob(root + '/text/*.loc')):
    rel = os.path.relpath(f, root).replace('/', '\\'); base = os.path.basename(f)
    rows = pack.read_loc(open(f, 'rb').read())
    data = pack.write_loc(efx.fix_rows([(k, sub(t) if HAN.search(t) else t, tt) for k, t, tt in rows], rows))
    files.append((rel, data))
    # priority hedge: loc keys resolve by sorted path, first wins. 20 '!' outranks every mod file and
    # NQ's text\000_*.loc; keeping the original name after the prefix keeps the mod's own fix-file order
    files.append(('text\\' + '!' * 20 + 'vi_' + base, data))
tl = root + '/ui/rtz/timeline/rtz_era_307bc.twui.xml'
x = open(tl, encoding='utf8').read(); assert x.count('text="前307年"') == 2
# same font as the vanilla timeline years (new_campaign.twui.xml date_text: Numbers 15, numbers_medium_on_white);
# the mod's Iskra-Bold / item_header_small (= Iskra-Bold 13) made "307 TCN" smaller and higher than "190 CN"
x = x.replace('text="前307年"', 'text="307 TCN"')
i0 = x.index('<date_text this="14C871D9-149B-5F9A-87F9-5EA5C29A3023" id="date_text"'); i1 = x.index('</date_text>', i0); blk = x[i0:i1]
assert blk.count('font_m_font_name="Iskra-Bold"') == 2 and blk.count('fontcat_name="item_header_small"') == 2
blk = blk.replace('font_m_font_name="Iskra-Bold"', 'font_m_font_name="Numbers"').replace('fontcat_name="item_header_small"', 'fontcat_name="numbers_medium_on_white"')
x = x[:i0] + blk + x[i1:]
files.append(('ui\\rtz\\timeline\\rtz_era_307bc.twui.xml', x.encode('utf8')))
print('ordinal turn rewrites:', ORD_COUNT, '| wrap functions replaced:', WRAP_COUNT)
# picture labels redrawn in Vietnamese (images/, made with ImageMagick + Noto Serif)
IMG = {'name_shi.png': 'ui\\rtz\\hud307\\name_shi.png', 'name_he.png': 'ui\\rtz\\hud307\\name_he.png',
       'name_xue.png': 'ui\\rtz\\hud307\\name_xue.png', 'name_zhi.png': 'ui\\rtz\\hud307\\name_zhi.png',
       'rtz_era307bc_decprep_codex_subtitle.png': 'ui\\rtz\\icons\\rtz_era307bc_decprep_codex_subtitle.png'}
for f, p in IMG.items(): files.append((p, open('images/' + f, 'rb').read()))
if fonts:
    _, ents = pack.read_pack(FONT_PACK)
    cuf = [e for e in ents if e[0].endswith('.cuf')]; assert len(cuf) == 86
    files += [(e[0], pack.get(FONT_PACK, e)) for e in cuf]
pack.write_pack(OUT, files)
print('wrote', OUT, len(files), 'files; strings left in Chinese:', left)
