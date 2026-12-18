"""Build the Vietnamese pack for 宋元明风云 Song-Yuan-Ming (Workshop 3848719508, !yuanmo_sym_core.pack).
usage: python3 -I tools/build.py <out_dir> [--no-fonts] [--workshop]  (--workshop: no vanilla main/hud_frontend menu files)
writes <out_dir>/songyuanming_vi.pack
translations: tm.json (base/NQ < 384 < Ming < hx25 final; tools/tm_build.py) < out/n*.json (names) < out/c*.json < out/r*.json
              < glossary.json exact rows (lead decisions) < fixes.json {zh: vi}; then post-processing below"""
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
tm = json.load(open('tm.json'))
tr = {i: tm[s] for i, s in enumerate(texts) if s in tm}
SRC_OF = {}
for f in sorted(glob.glob('out/n*.json')) + sorted(glob.glob('out/c*.json')) + sorted(glob.glob('out/r*.json')):
    if '.part' in f: continue
    for k, v in json.load(open(f)).items(): tr[int(k)] = v; SRC_OF[int(k)] = os.path.basename(f)
GL = json.load(open('glossary.json'))
for zh, vi in GL.items():
    if zh in idx and ' / ' not in vi: tr[idx[zh]] = vi[:1].upper() + vi[1:]
FIXED = set()
if os.path.exists('fixes.json'):
    for zh, vi in json.load(open('fixes.json')).items():
        if zh in idx: tr[idx[zh]] = vi; FIXED.add(idx[zh])
# all-caps terms leaked from heading-style TM entries (e.g. "KỸ NĂNG", "QUÂN TA") -> normal case
BIO_OPEN = '[Khởi đầu năm Chí Chính thứ 11 (1351)] '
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
    # Lua strips "^侧重风格：" from these (PATFIX below rewrites the pattern to the Vietnamese prefix)
    # 直辖 X in objectives = direct control ("trực tiếp nắm giữ X"), not "trực thuộc X" (= belongs to X); keep "X直辖的"
    if '直辖' in src and not re.search(r'直辖(的|于)|(由|归)[^，。；]{0,6}直辖', src):
        v = re.sub(r'\b(T|t)rực thuộc\b', lambda m: ('T' if m.group(1) == 'T' else 't') + 'rực tiếp nắm giữ', v)
    if '红巾' in src:  # one form across packs (hx25): Hồng Cân
        v = v.replace('Khăn Đỏ', 'Hồng Cân')
    if '京营' in src: v = re.sub(r'\b(K|k)inh doanh\b', lambda m: m.group(1) + 'inh quân', v)
    if src.startswith('【至正十一年（1351）开局】'):
        v = BIO_OPEN + re.sub(r'^\s*\[[^\]]*\]\s*', '', v, count=1)
    # frontend labels as in the reviewed base game (vi-review/nq, 2026-12-18): Lối chơi tập trung / Khởi đầu
    for _z, _lab in (('侧重风格：', 'Lối chơi tập trung: '), ('初始难度：', 'Khởi đầu: ')):
        if src.startswith(_z): v = _lab + re.sub(r'^[^:：\[]{1,40}[:：]\s*', '', v, count=1)
    tr[k] = v
# finalize-style pass (vi-review restyle: terms.json drop-ins, hx25 renames, dedup) on our own agent output only;
# TM strings from hx25 already went through vi-review/finalize.py
import finalize_sym as FZ
nfz = 0
for i in SRC_OF:
    if i in tr and i not in FIXED:
        v = FZ.fin(texts[i], tr[i]); nfz += v != tr[i]; tr[i] = v
print('finalize-style changes:', nfz)
# second build (2026-12-15): leftover literal Hán Việt in our agents' prose -> plain Vietnamese. Official titles,
# institutions and named campaigns (hành tỉnh, cần vương, mạc phủ, đông chinh, quân chế ...) stay.
PLAIN = [('quân bản bộ', 'quân dưới trướng'), ('tinh nhuệ bản bộ', 'tinh nhuệ dưới trướng'), ('Thát Đát bản bộ', 'Thát Đát chính'),
         ('chuyển chiến khắp', 'đánh khắp'), ('chuyển chiến', 'đánh khắp'), ('lễ pháp', 'lễ nghi phép tắc'), ('hô ứng', 'phối hợp'),
         ('hồi thư', 'trả lời'), ('chẩn tế', 'cứu tế'), ('công kiên', 'đánh thành'), ('đại phá', 'đánh tan'),
         ('cuộc đại cử', 'cuộc tiến quân lớn'), ('đại cử', 'dốc toàn lực'), ('kết trận', 'dàn trận'), ('tinh kỵ', 'kỵ binh tinh nhuệ'),
         ('nam hạ', 'xuống phía nam'), ('rơi vào khổ chiến', 'rơi vào trận chiến gian khổ'), ('khổ chiến', 'chiến đấu gian khổ'),
         ('quân giữ bản bộ', 'quân giữ thành dưới trướng'), ('bản bộ', 'dưới trướng'), ('thủ lĩnh bộ chúng', 'thủ lĩnh bộ tộc'),
         ('bộ chúng', 'người trong bộ tộc'), ('thu biên', 'thu nạp'), ('chính cục', 'tình hình chính trị'),
         ('chỉnh huấn', 'huấn luyện lại'), ('trưng điều', 'điều động'), ('đại vận hà', 'Đại Vận Hà')]
def _plain_rx(a):
    return re.compile(r'(?<![\wÀ-ỹ])(' + re.escape(a[0]) + '|' + re.escape(a[0].upper()) + ')' + re.escape(a[1:]) + r'(?![\wÀ-ỹ])')
PLAIN = [(_plain_rx(a), b) for a, b in PLAIN]
# terms.json forms that our agents shortened (專克 chuyên khắc chế, 备战 chuẩn bị chiến đấu)
PLAIN += [(re.compile(r'(?<![\wÀ-ỹ])([Cc])huyên khắc(?! chế)(?![\wÀ-ỹ])'), 'chuyên khắc chế'),
          (re.compile(r'(?<![\wÀ-ỹ])([Cc])huẩn bị chiến(?! đấu| tranh| thuật| lược| dịch| trận| công)(?![\wÀ-ỹ])'), 'chuẩn bị chiến đấu')]
npl = 0
for i in SRC_OF:
    if i not in tr or i in FIXED: continue
    v = tr[i]
    for rx, b in PLAIN:
        v = rx.sub(lambda m: (b[0].upper() + b[1:]) if m.group(1).isupper() else b, v)
    if v != tr[i] and not HAN.search(v): tr[i] = v; npl += 1
print('plain-term changes:', npl)
# bench glossaries (translation_bench, read-only) outrank our agents' own name rows, below hx25 / lead glossary
BENCH = json.load(open('bench_names.json')); HXR = json.load(open('tm_hx25.json'))
nb = 0
for i in SRC_OF:
    z = texts[i]
    if z in BENCH and z not in HXR and z not in GL and i not in FIXED and i in tr and tr[i].strip() != BENCH[z]:
        b = BENCH[z]
        if len(b.split()) == len(tr[i].split()) and all(x[:1].isupper() for x in b.split()): tr[i] = b; nb += 1
print('bench name rows applied:', nb)
# one spelling per name: name rows (glossary, hx25 TM, our names output) are canonical; close Hán Việt variants in
# longer strings are rewritten to them (vi-review/tools/names.py spans(), read-only import)
sys.path.insert(0, os.path.join(W, '..', 'vi-review', 'tools'))
import names as NM
GEO = json.load(open(os.path.join(W, '..', 'vi-review', 'geo', 'pack_fixes.json'))).get('sym', {})
canon = {}
for i, v in tr.items():
    z = texts[i]; v = v.strip()
    if re.fullmatch('[一-鿿]{2,4}', z) and len(v.split()) == len(z) and all(x[:1].isupper() for x in v.split()): canon[z] = v
for z, v in BENCH.items():
    if z not in canon and re.fullmatch('[一-鿿]{2,4}', z) and len(v.split()) == len(z) and all(x[:1].isupper() for x in v.split()): canon[z] = v
for z, v in GL.items():
    if re.fullmatch('[一-鿿]{2,5}', z) and len(v.split()) == len(z) and all(x[:1].isupper() for x in v.split()): canon[z] = v
# i/y in name syllables (owner rule, vi-review/nq/DECISIONS.md): Hy, Lý, Kỳ, Mỹ, Tỷ ... but Vi, Sĩ, Mi, Ti
_SUR = re.compile('[吕长段任曾]')
canon = {z: NM._iy(NM.apply('hx25', z, v) if _SUR.search(z) else v) for z, v in canon.items()}
byfirst = collections.defaultdict(list)
for z in sorted(canon, key=len, reverse=True): byfirst[z[0]].append(z)
nfix = 0
for i in list(tr):
    s0 = texts[i]
    if s0 in canon:
        _t = tr[i].strip()
        if _t != canon[s0] and NM._iy(NM.apply('hx25', s0, _t) if _SUR.search(s0) else _t) == canon[s0]: tr[i] = canon[s0]; nfix += 1
        continue
    v = tr[i]
    found = {z for j, ch in enumerate(s0) for z in byfirst.get(ch, ()) if s0.startswith(z, j)}
    for z in sorted(found, key=len, reverse=True):
        to = canon[z]; ts = to.lower().split()
        for a_, b_, f in reversed(NM.spans(z, v, to)):
            fs = f.lower().split()
            if f != to and len(fs) == len(ts) and 0 < sum(x != y for x, y in zip(fs, ts)) <= max(1, len(ts) // 2):
                v = v[:a_] + to + v[b_:]; nfix += 1
    # surname rules (owner 2026-12-18: 吕 Lã, 长孙 Trưởng Tôn, 段 Đoàn, 任 Nhậm, 曾 Tăng; vi-review names.py SURNAME)
    v = NM.apply('hx25', s0, v) if re.search('[吕长段任曾]', s0) else v
    # place spellings of the geo check (vi-review/geo/pack_fixes.json, 'sym' set): old forms where the source has the place
    for _z, _g in GEO.items():
        if _z in s0:
            for _f in _g['from']: v = re.sub(r'(?<![\w])' + re.escape(_f) + r'(?![\w])', _g['to'], v)
    tr[i] = v
print('name spellings unified:', nfix)
# i/y in every run of 2+ capitalised syllables (owner rule; Tý/Tỵ of the earthly branches stay): Chu Tế Hi -> Chu Tế Hy
_U = 'A-ZĐÂĂÊÔƠƯÁÀẢÃẠẤẦẨẪẬẮẰẲẴẶÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ'
_RUN = re.compile(r'(?<![\w])[%s][^\W\d_]*(?:[ -][%s][^\W\d_]*)+(?![\w])' % (_U, _U))
_iyr = lambda m: ' '.join(w if w in ('Tý', 'Tỵ', 'TÝ', 'TỴ') else NM._iy(w) for w in m.group(0).split(' '))
niy = 0
for i in list(tr):
    if i in FIXED: continue
    v = _RUN.sub(_iyr, tr[i])
    if v != tr[i]: tr[i] = v; niy += 1
print('i/y name runs:', niy)
res = FZ.residue((texts[i], tr[i]) for i in SRC_OF if i in tr)
print('terms residue in our output:', sum(res.values()), res.most_common(12))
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
# Lua literals used as match patterns / guards against translated text (not displayed)
LUA_LIT = {'年': '[Nn]ăm',                                            # sy_22_dual_ui: date:find('年')
           '^侧重风格：': '^Phong cách: ',                               # string.gsub(style, "^侧重风格：", "")
           '^.-（.-第.-回合）：(.+)$': '^.-%(.-lượt.-%)%s*:%s*(.+)$',      # sy_22_dual_ui: strip "(... lượt N): "
           '^.-回合.-必发(.*)$': '^.-[Cc]hắc chắn xảy ra ở lượt %d+(.*)$',  # sy_22_dual_ui trackB: "Chắc chắn xảy ra ở lượt N: ..."
           '^第 %d+ 回合触发(.*)$': '^Kích hoạt ở lượt %d+(.*)$',              # sy_22_dual_ui trackB: "Kích hoạt ở lượt N: ..."
           '至正十一年（1351）开局': BIO_OPEN[1:-6]}                       # 1351 bio prefix guard (no parentheses: pattern)
# composite keys "摄政|faction|office|name|rank" are compared with Loc("politics_character_regent")..; NQ says Nhiếp chính
PIPE_PART = {'摄政': 'Nhiếp chính'}
def lua_lit(s):
    if s in LUA_LIT: STATS['lit'] += 1; return LUA_LIT[s]
    if '|' in s:
        parts = s.split('|'); STATS['pipe'] += 1
        return '|'.join(PIPE_PART.get(x) or (sub(x) if HAN.search(x) else x) for x in parts)
    return sub(s)
def lua(path):
    d = name_fix(open(path, encoding='utf8').read())
    repl = {}
    for L, s in lua_strings_all(d):
        repl[L.start()] = (L.end(), lua_requote(L, lua_lit(s)))
    out = []; pos = 0
    for st in sorted(repl):
        en, r = repl[st]; out.append(d[pos:st]); out.append(r); pos = en
    out.append(d[pos:]); d = ''.join(out)
    for a, b in LUA_POST.get(os.path.basename(path), ()):
        assert d.count(a) == 1, (path, a, d.count(a)); d = d.replace(a, b); STATS['post'] += 1
    return wrap_fix(d, path).encode('utf8')
# per-file edits after translation (user, 2026-12-15): the historical-event list (sy_22_dual_ui) showed
# "YM1351-19 Mùa thu năm Chí Chính thứ 18 · <title>" per row, too long for the 350px rows: show only the title (code,
# season and year stay in the hover tip). Page label: '第 N / M 页' is a page count, not a turn ("Trang N / M").
LUA_POST = {'sy_22_dual_ui.lua': [
    ("kit.toggle(w,'sy_dual_select_'..i,badge..ev.id..' '..title,",
     "local _d,_t=title:match('^(.-) · (.+)$'); if _d and _d:find('[Nn]ăm') then title=_t end\n  "
     "kit.toggle(w,'sy_dual_select_'..i,badge..title,"),
    ("'Lượt '..V.page..' / '..total_pages..' trang'", "'Trang '..V.page..' / '..total_pages")]}
XT = re.compile(r'\btext="([^"]*)"')
# per-key overrides: the date format follows NQ / vanilla ("207 CN"), not "%d năm" (which reads as a duration)
KEYFIX = {'random_localisation_strings_string_year_format': '%d CN'}
CAPS_UI = ('main.twui.xml', 'new_campaign.twui.xml')   # frontend buttons/tabs: ALL CAPS like NQ ("XEM BẢN ĐỒ")
def xml(path):
    d = open(path, encoding='utf8').read()
    up = os.path.basename(path) in CAPS_UI
    def r(m):
        s = m.group(1)
        if not HAN.search(s): return m.group(0)
        v = sub(s)
        if up and v != s: v = v.upper()
        return 'text="' + (escape(v, {'"': '&quot;'}) if v != s else s) + '"'
    return XT.sub(r, d).encode('utf8')

cuf = []
if fonts:
    _, ents = pack.read_pack(FONT_PACK)
    cuf = [(e[0], pack.get(FONT_PACK, e)) for e in ents if e[0].endswith('.cuf')]; assert len(cuf) == 86
# faction display names: the Vietnamese state is shown as Đại Việt (not the Chinese-side 安南), as in the 1360 pack
# (user choice 2026-12-11); only the faction's own keys — regions and narrative text keep An Nam
RENAME = {'yuanmo_faction_annan': ('An Nam', 'Đại Việt')}
NAMES = {}
def rename(k, t):
    if k in NAMES: return NAMES[k]
    for fk, (old, new) in RENAME.items():
        if k.startswith('factions_') and k.endswith('_' + fk):
            assert old in t, (k, t)
            t = t.replace(old, new)
    return t

os.makedirs(OUT, exist_ok=True)
NAME_OUT = 'songyuanming_vi.pack'
root = 'src/main'; files = []; left = 0; STATS.clear()
for f in sorted(glob.glob(root + '/script/**/*.lua', recursive=True)):
    files.append((os.path.relpath(f, root).replace('/', '\\'), lua(f)))
for f in sorted(glob.glob(root + '/ui/**/*.xml', recursive=True)):
    files.append((os.path.relpath(f, root).replace('/', '\\'), xml(f)))
for f in sorted(glob.glob(root + '/text/**/*.loc', recursive=True)):
    rel = os.path.relpath(f, root).replace('/', '\\')
    rows = pack.read_loc(open(f, 'rb').read())
    data = pack.write_loc(efx.fix_rows([(k, KEYFIX.get(k) or rename(k, sub(t) if HAN.search(t) else t), tt) for k, t, tt in rows], rows))
    files.append((rel, data))
    # priority hedge: 20 '!' outranks every other loc (the mod's own up to 8 '!', NQ's text\000_*); relative order kept
    files.append(('text\\' + '!' * 20 + 'vi_' + rel[len('text\\'):].replace('\\', '_'), data))
# extra/: non-text fixes (captain cards for unit-led retinues: tools/captain_cards.py)
for f in sorted(glob.glob('extra/**/*', recursive=True)):
    if os.path.isfile(f):
        files.append((os.path.relpath(f, 'extra').replace('/', '\\'), open(f, 'rb').read()))
out = os.path.join(OUT, NAME_OUT)
# main menu + its background: the game's own layout instead of the mod's restyle (user choice 2026-12-15). The mod's main.twui.xml is
# purely cosmetic (logo lockup, ink panels, button plates; no script uses its components), so ship vanilla's at the
# same path; our pack loads above the mod and wins.
VANILLA_DATA = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/data.pack'
# hud_frontend.twui.xml: the mod adds a static painting + mist layer (ym_lobby_bg_static / ym_lobby_parallax_mist) over
# the game's 3D menu scene; vanilla's copy restores the original background.
VANILLA_UI = ['ui\\frontend ui\\main.twui.xml', 'ui\\frontend ui\\hud_frontend.twui.xml']
_ve = {e[0].lower(): e for e in pack.read_pack(VANILLA_DATA)[1]}
# LOCAL-ONLY preference: the Workshop release is built with --workshop and keeps the mod's own (translated) menu files
for MAIN in ([] if '--workshop' in sys.argv else VANILLA_UI):
    assert MAIN in _ve, 'vanilla file not found: ' + MAIN
    files = [x for x in files if x[0].lower() != MAIN] + [(MAIN, pack.get(VANILLA_DATA, _ve[MAIN]))]
pack.write_pack(out, files + cuf)
print(NAME_OUT, len(files) + len(cuf), 'files | wrap functions', STATS['wrap'], '| name joins spaced', STATS['names'],
      '| lua pattern literals', STATS['lit'], '| pipe literals', STATS['pipe'], '| strings left in Chinese', left)
