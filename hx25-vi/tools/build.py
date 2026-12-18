"""Build the Vietnamese packs for 绍宋 1127 and 元末 1360 (V2.5).
usage: python3 -I tools/build.py <out_dir> [--no-fonts]
writes <out_dir>/shaosong1127_vi.pack and <out_dir>/yuanmo1360_vi.pack
translations: TM (base game via NQ, rtz 384, Ming 1644) < out/n*.json (names) < out/c*.json < fixes.json {zh: vi}"""
import re, json, os, sys, glob, unicodedata, collections
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack

# effect wording layer: one form per effect label (../vi-review/effects/efx.py + effect_forms.json)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'vi-review', 'effects')); import efx
from common import HAN, lua_strings_all, lua_requote

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PACK = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3833295543/ming1644_vi.pack'
OUT = os.path.abspath(sys.argv[1]); fonts = '--no-fonts' not in sys.argv
os.chdir(W)
texts = json.load(open('uniq.json')); idx = {s: i for i, s in enumerate(texts)}
tm = {}
for f in ('tm_base.json', '../rtz384lm-vi/tm384.json', 'tm_ming.json'): tm.update(json.load(open(f)))
tr = {i: tm[s] for i, s in enumerate(texts) if s in tm}
for f in sorted(glob.glob('out/n*.json')) + sorted(glob.glob('out/c*.json')) + sorted(glob.glob('out/r*.json')):
    for k, v in json.load(open(f)).items(): tr[int(k)] = v
FIXED = set()
if os.path.exists('fixes.json'):
    for zh, vi in json.load(open('fixes.json')).items():
        if zh in idx: tr[idx[zh]] = vi; FIXED.add(idx[zh])
# plain-Vietnamese restyle + consistency pass (computed in ../vi-review, tools/finalize.py): {source: vi}
_FINAL = os.path.join(W, '..', 'vi-review', 'final', 'hx25.json')
FINAL = json.load(open(_FINAL)) if os.path.exists(_FINAL) else {}
for _i, _s in enumerate(texts):
    if _s in FINAL and _i in tr: tr[_i] = FINAL[_s]
print('restyle overrides applied:', sum(1 for _s in texts if _s in FINAL))
# all-caps terms leaked from heading-style TM entries (e.g. "KỸ NĂNG", "QUÂN TA") -> normal case
UP = 'A-ZĐÂĂÊÔƠƯÁÀẢÃẠẤẦẨẪẬẮẰẲẴẶÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ'
CAPS = re.compile(r'(?<![\w])([%s]{2,}(?:[ ][%s]{2,})*)(?![\w])' % (UP, UP))
KEEP = re.compile(r'^(?:[IVXLC]+|AI|ERROR|SS|NPC|DLC|CEO|UI|MP|HP|OK|ID|CQI|TM|LOG)$')
CUR = ['']
def decap(m):
    w = m.group(1)
    if all(KEEP.match(x) or x in CUR[0] for x in w.split()): return w
    s = m.string[:m.start()].rstrip(' "“«')
    low = w.lower()
    return low[0].upper() + low[1:] if (not s or s[-1] in '\n[(（:：.!?。|｜·' or s.endswith('\\n')) else low
for k in list(tr):
    if re.match(r'https?://', texts[k]): del tr[k]; continue   # citation URLs stay as in the original
    v = unicodedata.normalize('NFC', tr[k]); src = texts[k]
    if '\n' in src and '\\n' not in src: v = v.replace('\\n', '\n')
    # some translators copied the colored "[重装]" marker from a sibling unit name into plain names
    if '[[col' not in src and '[[col:red]][' in v:
        v = re.sub(r'\[\[col:red\]\]\[(Trọng giáp|Giáp nặng)\]\[\[/col\]\]', lambda m: m.group(1).lower(), v)
    CUR[0] = src; v = CAPS.sub(decap, v)
    # align with vanilla (NQ) terms: 派系声望 = Uy vũ thế lực, 部曲 (retinue, in stat lines) = cánh quân
    if '派系声望' in src: v = re.sub(r'(?i)\b(u)y vọng thế lực|\b(d)anh vọng thế lực', lambda m: ('U' if (m.group(1) or m.group(2)).isupper() else 'u') + 'y vũ thế lực', v)
    if '部曲' in src and re.search(r'[+\-]\d', src):
        v = re.sub(r'\b(B|b)ộ khúc', lambda m: ('C' if m.group(1) == 'B' else 'c') + 'ánh quân', v)
    # frontend labels as in the reviewed base game (NQ review): 侧重风格： Lối chơi tập trung, 初始难度： Khởi đầu
    for _z, _lab in (('侧重风格：', 'Lối chơi tập trung: '), ('初始难度：', 'Khởi đầu: ')):
        if src.startswith(_z): v = _lab + re.sub(r'^[^:：\[]{1,40}[:：]\s*', '', v, count=1)
    tr[k] = v
# effect lines inside other texts (faction traits, Lua tooltips): one form per effect label (efx inline rules)
for _i in list(tr): tr[_i] = efx.fix_text(tr[_i], texts[_i])
TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]')
NUM = re.compile(r'\d+')
bad = {}
for i, v in tr.items():
    s = texts[i]
    if sorted(TAG.findall(s)) != sorted(TAG.findall(v)): bad[i] = 'tags'
    elif HAN.search(v): bad[i] = 'han-left'
    elif i not in FIXED and collections.Counter(NUM.findall(s)) - collections.Counter(NUM.findall(v)): bad[i] = 'numbers'
missing = [i for i in range(len(texts)) if i not in tr and not re.match(r'https?://', texts[i])]
print('translated', len(tr) - len(bad), 'of', len(texts), '| missing', len(missing), '| flagged (kept zh)', len(bad),
      dict(collections.Counter(bad.values())))
json.dump({str(i): [r, texts[i], tr[i]] for i, r in bad.items()}, open('flagged.json', 'w'), ensure_ascii=False, indent=1)
json.dump([texts[i] for i in missing], open('missing.json', 'w'), ensure_ascii=False, indent=1)
for i in bad: del tr[i]
left = 0
def sub(s):
    global left
    i = idx.get(s)
    if i is not None and i in tr: return tr[i]
    left += 1; return s

# --- Lua fixes --------------------------------------------------------------------------------------------
VI_WRAP = open(os.path.join(W, 'tools', 'vi_wrap.lua'), encoding='utf8').read()
STATS = collections.Counter()
def wrap_fix(d, path):
    base = os.path.basename(path)
    heads = []
    if base.endswith('_ui_kit.lua') and 'governance' not in base: heads.append(('function kit.wrap(text, width)', ''))
    if 'governance_ui_kit' in base: heads.append(('function kit.wrap(text, width)', '\ttext = coerce_text(text);\n'))
    if base.endswith('era_powers.lua'): heads.append(('local function wrap(text, width)', ''))
    for head, pro in heads:
        i = d.find('\n' + head + '\n')
        if i < 0: print('  WARN wrap head not found', base, head); continue
        j = d.index('\nend;\n', i)
        d = d[:i] + '\n' + head + '\n' + pro + VI_WRAP + d[j:]; STATS['wrap'] += 1
    return d
# surname .. forename: insert a space (Vietnamese "Nhạc Phi", not "NhạcPhi"); all uses are display/log strings
NAME = re.compile(r'(get_surname\(\)[^\n]*?)(\s*\.\.\s*)(?=\(?\s*(?:effect\.get_localised_string|localised)\s*\((?:[^\n]*?)get_forename\(\))')
def name_fix(d):
    d, n = NAME.subn(lambda m: m.group(1) + ' .. " " .. ', d); STATS['names'] += n
    return d
def lua(path):
    d = name_fix(open(path, encoding='utf8').read())
    repl = {}
    for L, s in lua_strings_all(d):
        repl[L.start()] = (L.end(), lua_requote(L, sub(s)))
    out = []; pos = 0
    for st in sorted(repl):
        en, r = repl[st]; out.append(d[pos:st]); out.append(r); pos = en
    out.append(d[pos:]); d = ''.join(out)
    return wrap_fix(d, path).encode('utf8')
XT = re.compile(r'\btext="([^"]*)"')
# per-key overrides: the date format follows NQ / vanilla ("207 CN"), not "%d năm" (which reads as a duration)
KEYFIX = {'random_localisation_strings_string_year_format': '%d CN'}
def xml(path):
    d = open(path, encoding='utf8').read()
    def r(m):
        s = m.group(1)
        if not HAN.search(s): return m.group(0)
        v = sub(s)
        return 'text="' + (escape(v, {'"': '&quot;'}) if v != s else s) + '"'
    return XT.sub(r, d).encode('utf8')

cuf = []
if fonts:
    _, ents = pack.read_pack(FONT_PACK)
    cuf = [(e[0], pack.get(FONT_PACK, e)) for e in ents if e[0].endswith('.cuf')]; assert len(cuf) == 86
# faction display names: the Vietnamese state is shown as Đại Việt (not the Chinese-side 安南 / 交趾); only the faction's own
# keys (name, adjective, rebels, attack/defend lines) — regions and narrative text keep An Nam / Giao Chỉ
RENAME = {'yuanmo_faction_annan': ('An Nam', 'Đại Việt'), 'shaosong_faction_jiaozhi': ('Giao Chỉ', 'Đại Việt')}
# character names that read badly as plain transliterations (user choice 2026-12-11): personal name only
NAMES = {'names_name_2027550092': 'Lý Dương Hoán',      # 李阳焕（李神宗）
         'names_name_2028550045': 'Trần Hạo'}           # 陈裕宗陈暭
def rename(k, t):
    if k in NAMES: return NAMES[k]
    for fk, (old, new) in RENAME.items():
        if k.startswith('factions_') and k.endswith('_' + fk):
            assert old in t, (k, t)
            t = t.replace(old, new)
    return t

os.makedirs(OUT, exist_ok=True)
for camp, name in (('song', 'shaosong1127_vi.pack'), ('yuan', 'yuanmo1360_vi.pack')):
    root = 'src/' + camp; files = []; left = 0; STATS.clear()
    for f in sorted(glob.glob(root + '/script/**/*.lua', recursive=True)):
        files.append((os.path.relpath(f, root).replace('/', '\\'), lua(f)))
    for f in sorted(glob.glob(root + '/ui/**/*.xml', recursive=True)):
        files.append((os.path.relpath(f, root).replace('/', '\\'), xml(f)))
    for f in sorted(glob.glob(root + '/text/**/*.loc', recursive=True)):
        rel = os.path.relpath(f, root).replace('/', '\\')
        rows = pack.read_loc(open(f, 'rb').read())
        data = pack.write_loc(efx.fix_rows([(k, KEYFIX.get(k) or rename(k, sub(t) if HAN.search(t) else t), tt) for k, t, tt in rows], rows))
        files.append((rel, data))
        # priority hedge: 20 '!' outranks every other loc (the mod's own up to 8 '!', NQ's text\000_*)
        files.append(('text\\' + '!' * 20 + 'vi_' + rel[len('text\\'):].replace('\\', '_'), data))
    # extra_<camp>/: non-text fixes (captain cards for unit-led retinues: tools/captain_cards.py <camp>)
    for f in sorted(glob.glob('extra_%s/**/*' % camp, recursive=True)):
        if os.path.isfile(f):
            files.append((os.path.relpath(f, 'extra_' + camp).replace('/', '\\'), open(f, 'rb').read()))
    out = os.path.join(OUT, name)
    pack.write_pack(out, files + cuf)
    print(name, len(files) + len(cuf), 'files | wrap functions', STATS['wrap'], '| name joins spaced', STATS['names'],
          '| strings left in Chinese', left)
