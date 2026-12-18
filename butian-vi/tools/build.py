"""Build the Vietnamese pack for 补天 Butian (Workshop 3824875707, zz_lt_sanguo_juben.pack): 207 Red Cliffs + 280 All-Stars.
usage: python3 -I tools/build.py <out_dir> [--no-fonts]
writes <out_dir>/butian_vi.pack
translations: tm.json (ming/hx25 UI < 384 < NQ base < NQ reviewed) < canon names (vi-review/nq/canon_names.json)
              < out/n*.json (names) < out/c*.json < out/r*.json < glossary.json exact rows < fixes.json {zh: vi};
              then our surname rules, name unification against canon, term post-processing
dormant start dates (211/218/225/234/249/263): their loc files and script folders are not shipped (mod's Chinese stays),
except their frontend timeline rows (campaign name/description, leader names) in a hedge loc"""
import re, json, os, sys, glob, unicodedata, collections
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack

# effect wording layer: one form per effect label (../vi-review/effects/efx.py + effect_forms.json)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'vi-review', 'effects')); import efx
from common import HAN, lua_strings_all, lua_requote, loc_rows
from luascope import decide
from names_rules import fix_names, CANON
from extract import dormant, dormant_key, FRONT_KEYS

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.dirname(W)
FONT_PACK = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3833295543/ming1644_vi.pack'
OUT = os.path.abspath(sys.argv[1]); fonts = '--no-fonts' not in sys.argv
os.chdir(W)
texts = json.load(open('uniq.json')); idx = {s: i for i, s in enumerate(texts)}
tm = json.load(open('tm.json'))
tr = {}; ORIGIN = {}
for i, s in enumerate(texts):
    if s in tm: tr[i] = tm[s]; ORIGIN[i] = 'tm'
    if len(s) >= 2 and s in CANON: tr[i] = CANON[s]; ORIGIN[i] = 'canon'
SRC_OF = {}
for f in sorted(glob.glob('out/n*.json')) + sorted(glob.glob('out/c*.json')) + sorted(glob.glob('out/r*.json')):
    if '.part' in f: continue
    for k, v in json.load(open(f)).items():
        if int(k) < len(texts): tr[int(k)] = v; SRC_OF[int(k)] = os.path.basename(f); ORIGIN[int(k)] = 'agent'
GL = json.load(open('glossary.json'))
for zh, vi in GL.items():
    if zh in idx: tr[idx[zh]] = vi[:1].upper() + vi[1:]; ORIGIN[idx[zh]] = 'gl'
FIXED = set()
if os.path.exists('fixes.json'):
    for zh, vi in json.load(open('fixes.json')).items():
        if zh in idx: tr[idx[zh]] = vi; FIXED.add(idx[zh]); ORIGIN[idx[zh]] = 'fix'

UP = 'A-ZĐÂĂÊÔƠƯÁÀẢÃẠẤẦẨẪẬẮẰẲẴẶÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ'
CAPS = re.compile(r'(?<![\w])([%s]{2,}(?:[ ][%s]{2,})*)(?![\w])' % (UP, UP))
KEEP = re.compile(r'^(?:[IVXLC]+|AI|ERROR|SS|NPC|DLC|CEO|UI|MP|HP|OK|ID|CQI|TM|LOG|MOD|MTU|TUP|TROM|NGC|UAD|ESC|CN)$')
CUR = ['']
def decap(m):
    w = m.group(1)
    if all(KEEP.match(x) or x in CUR[0] for x in w.split()): return w
    s = m.string[:m.start()].rstrip(' "“«')
    low = w.lower()
    return low[0].upper() + low[1:] if (not s or s[-1] in '\n[(（:：.!?。|｜·' or s.endswith('\\n')) else low
STYLE_PREFIX = 'Lối chơi tập trung: '
TERM_POST = [
    (lambda z: '单挑' in z, 'giao đấu', 'đấu tướng'),                                   # Duel
    (lambda z: re.search(r'粮草[^，。\n]{0,6}[+\-−]\s*\d|[+\-]\d+[^，。]{0,3}粮草', z), 'lương thảo', 'lương thực'),  # Food (stat)
    (lambda z: '建筑' in z, 'kiến trúc', 'công trình'),                                 # Building
    (lambda z: '贸易' in z and '商' not in z, 'thương mại', 'giao thương'),              # Trade
    (lambda z: '名将集结' in z, 'danh tướng hội tụ', 'quần anh hội tụ'),                # 280 start date name (owner 2026-12-18)
]
for k in list(tr):
    src = texts[k]
    if re.match(r'https?://', src): del tr[k]; continue
    v = unicodedata.normalize('NFC', tr[k])
    if '\n' in src and '\\n' not in src: v = v.replace('\\n', '\n')
    CUR[0] = src; v = CAPS.sub(decap, v)
    if '派系声望' in src: v = re.sub(r'(?i)\b(u)y vọng thế lực|\b(d)anh vọng thế lực', lambda m: ('U' if (m.group(1) or m.group(2)).isupper() else 'u') + 'y vũ thế lực', v)
    if '部曲' in src and re.search(r'[+\-]\d', src):
        v = re.sub(r'\b(B|b)ộ khúc', lambda m: ('C' if m.group(1) == 'B' else 'c') + 'ánh quân', v)
    if '直辖' in src and not re.search(r'直辖(的|于)|(由|归)[^，。；]{0,6}直辖', src):
        v = re.sub(r'\b(T|t)rực thuộc\b', lambda m: ('T' if m.group(1) == 'T' else 't') + 'rực tiếp nắm giữ', v)
    if src.startswith('侧重风格：'): v = STYLE_PREFIX + re.sub(r'^[^:：]{1,40}[:：]\s*', '', v, count=1)
    for cond, a_, b_ in TERM_POST:   # align with vi-review/nq/TERMS.md (vanilla UI terms, NQ review lead)
        if cond(src): v = re.sub(r'(?<![\w\u00C0-\u1EF9])(%s)' % a_, lambda m: b_[0].upper() + b_[1:] if m.group(1)[0].isupper() else b_, v, flags=re.I)
    if re.search(r'[+＋\-－]\s*\d', src): v = efx.fix_text(v, src)   # effect lines in payload / Lua texts: one form per effect label
    if '将军' in src:   # DECISIONS: "Phiêu Kỵ tướng quân" - title words capitalised, "tướng quân" lower case after them
        v = re.sub(r'(?<=[\w\u00C0-\u1EF9]) Tướng Quân\b', ' tướng quân', v); v = v.replace('Tướng Quân', 'Tướng quân')
    if k not in FIXED: v = fix_names(src, v)
    tr[k] = v

# one spelling per name: canon (vanilla names with our decisions) + glossary + our name rows; close Hán Việt variants
# in longer strings are rewritten to them (vi-review/tools/names.py spans(), read-only import)
sys.path.insert(0, os.path.join(P, 'vi-review', 'tools'))
import names as NM
canon = {}
def namey(z, v, n=4): return re.fullmatch('[一-鿿]{2,%d}' % n, z) and len(v.split()) == len(z) and all(x[:1].isupper() for x in v.split())
for i, v in tr.items():
    z = texts[i]; v = v.strip()
    if ORIGIN.get(i) == 'agent' and SRC_OF.get(i, '').startswith('n') and namey(z, v): canon[z] = v
for z, v in CANON.items():
    if namey(z, v): canon[z] = v
for z, v in GL.items():
    if namey(z, v, 5): canon[z] = v
# canon audit 2026-12-18 (vi-review/nq canon_fix.json, canon_changes.json {zh: [previous canon, new]}): the NQ review
# lead corrected wrong readings in canon (郭汜 Quách Dĩ, 刘禅 Lưu Thiện, 田楷 Điền Khải, 李 Lý, 邴 Bỉnh, 援 Viện ...).
# Agents here were hinted the previous canon forms (chunk tm) and NQ's per-character rows (vnames.json, same tie
# problem), so: (1) our own name rows get the corrected reading of each corrected character where they used a stale
# one; (2) previous full canon forms are stale aliases of the name (added to ALIAS below).
_NQD = os.path.join(P, 'vi-review', 'nq')
CCH = json.load(open(f'{_NQD}/canon_changes.json')) if os.path.exists(f'{_NQD}/canon_changes.json') else {}
_CF = json.load(open(f'{_NQD}/canon_fix.json')) if os.path.exists(f'{_NQD}/canon_fix.json') else {}
_CM = json.load(open(f'{_NQD}/canon_meta.json')) if os.path.exists(f'{_NQD}/canon_meta.json') else {}
_VN = json.load(open('vnames.json')) if os.path.exists('vnames.json') else {}
FIX1 = {z: CANON[z] for z in CCH if len(z) == 1 and z in CANON}
STALE1 = {}
for c, to in FIX1.items():
    st = {CCH[c][0], _VN.get(c, '')} | set(_CM.get(c, {}).get('forms', {}))
    STALE1[c] = {x for x in st if x and len(x.split()) == 1 and x.lower() != to.lower()}
nstale = collections.Counter()
for z in list(canon):
    if z in CANON or z in GL: continue                       # vanilla names / lead glossary: already decided
    sy = canon[z].split()
    if len(sy) != len(z): continue
    new = [FIX1[c] if c in STALE1 and x in STALE1[c] else x for c, x in zip(z, sy)]
    if new != sy:
        old = canon[z]; canon[z] = ' '.join(new); CCH[z] = [old, canon[z]]; nstale['char'] += 1
        for i in [idx[z]] if z in idx else []:
            if i in tr and tr[i].strip() == old and i not in FIXED: tr[i] = canon[z]; nstale['row'] += 1
for z, (old, new) in CCH.items():
    if len(z) >= 2 and z in idx and idx[z] in tr and tr[idx[z]].strip() == old and z in canon and idx[z] not in FIXED:
        tr[idx[z]] = canon[z]; nstale['exact'] += 1
print('canon audit: own name rows re-read', dict(nstale), {z: v for z, v in CCH.items() if z not in CANON})
byfirst = collections.defaultdict(list)
for z in sorted(canon, key=len, reverse=True): byfirst[z[0]].append(z)
ALIAS = collections.defaultdict(set)
# geo check 2026-12-18 (vi-review/nq/canon_fix.json place entries, "from"): superseded place spellings are stale aliases
# (下邳 Hạ Bi -> Hạ Bì, owner; 并州 Tinh Châu -> Tịnh Châu, 乐安 Nhạc An -> Lạc An, 枹罕 Bào Hãn -> Phù Hãn ...)
for z, d in _CF.items():
    if isinstance(d, dict) and d.get('from') and z in canon:
        ALIAS[z].update(f for f in d['from'] if f.lower() != canon[z].lower() and len(f.split()) == len(canon[z].split()))
for f in glob.glob('chunks/[cnr][0-9][0-9][0-9].json'):
    for e in json.load(open(f)):
        for z, hv in (e.get('tm') or {}).items():
            if z in canon and hv.lower() != canon[z].lower() and len(hv.split()) == len(canon[z].split()) and all(x[:1].isupper() for x in hv.split()):
                ALIAS[z].add(hv)
for z, (old, new) in CCH.items():   # canon audit: previous canon spellings are stale aliases
    if len(z) >= 2 and z in canon and old.lower() != canon[z].lower() and len(old.split()) >= 2:
        ALIAS[z].add(old)
CVALS = collections.Counter(v.lower() for v in canon.values())
GALIAS = {a_: canon[z] for z, al in ALIAS.items() for a_ in al if not CVALS[a_.lower()] and len(a_.split()) == len(canon[z].split())}   # alias is nobody's name: replace anywhere
# readings of every other character in a row (guard for the stale-syllable pass): hv_full + canon + NQ name rows
HVR = collections.defaultdict(set)
for c, rs in json.load(open(os.path.join(P, 'vi-review', 'hv_full.json'))).items(): HVR[c].update(x.lower() for x in rs)
for c, m in _CM.items():
    if len(c) == 1: HVR[c].update(x.lower() for x in list(m.get('forms', {})) + [m['vi']] if len(x.split()) == 1)
for c, x in _VN.items(): HVR[c].add(x.lower())
STALE_C = set(STALE1) - {'干'}   # 干: Can / Cán / Càn (桑干) all occur, context decides
NSTALE1 = collections.Counter()
nfix = 0
for i in list(tr):
    s0 = texts[i]
    if s0 in canon or i in FIXED: continue
    v = tr[i]
    found = {z for j, ch in enumerate(s0) for z in byfirst.get(ch, ()) if s0.startswith(z, j)}
    for z in sorted(found, key=len, reverse=True):
        to = canon[z]; ts = to.lower().split()
        for a_, b_, f in reversed(NM.spans(z, v, to)):
            fs = f.lower().split()
            if f != to and len(fs) == len(ts) and 0 < sum(x != y for x, y in zip(fs, ts)) <= max(1, len(ts) // 2):
                v = v[:a_] + to + v[b_:]; nfix += 1
    for z in found:   # stale spellings agents were hinted before canon changed (chunk tm hints) + manual list
        for a_ in ALIAS.get(z, ()):
            v2 = re.sub(r'(?<![\w\u00C0-\u1EF9])' + re.escape(a_) + r'(?![\w\u00C0-\u1EF9])', canon[z], v)
            if v2 != v: v = v2; nfix += 1
    for c in STALE_C.intersection(s0):   # canon audit: stale reading of a corrected character, as a capitalised syllable
        for x in STALE1[c]:
            if x not in v or any(x.lower() in HVR.get(o, ()) for o in set(s0) if o != c): continue   # another char reads x
            v2 = re.sub(r'(?<![\w\u00C0-\u1EF9])' + re.escape(x) + r'(?![\w\u00C0-\u1EF9])', FIX1[c], v)
            if v2 != v: v = v2; nfix += 1; NSTALE1[c] += 1
    for a_, to in GALIAS.items():
        if a_ in v:
            v2 = re.sub(r'(?<![\w\u00C0-\u1EF9])' + re.escape(a_) + r'(?![\w\u00C0-\u1EF9])', to, v)
            if v2 != v: v = v2; nfix += 1
    tr[i] = v
print('name spellings unified:', nfix, '| global aliases', GALIAS, '| stale single readings', dict(NSTALE1))

# quoted names follow their own row: 「X」 in a source whose X is itself a translated string (effect / skill / event
# title) -> the i-th “...” in the translation becomes that row's text, when the quote counts line up
ZQ = re.compile(r'「([^」\n]{1,16})」|『([^』\n]{1,16})』|“([^”\n]{1,16})”'); VQ = re.compile(r'“([^”\n]*)”')
nq_sync = nq_skip = 0; QLOG = {}
for i in list(tr):
    s0 = texts[i]
    if '「' not in s0 and '『' not in s0: continue
    zq = [next(g for g in m.groups() if g is not None) for m in ZQ.finditer(s0)]
    v = tr[i]; vq = list(VQ.finditer(v))
    if len(zq) != len(vq): nq_skip += 1; continue
    for m, z in reversed(list(zip(vq, zq))):
        j = idx.get(z)
        if j is None or j == i or j not in tr: continue
        t = tr[j].strip()
        if not t or '“' in t or '\n' in t or '\n' in t or len(t) > 60: continue
        if m.group(1) != t: QLOG.setdefault(str(i), []).append([m.group(1), t]); v = v[:m.start(1)] + t + v[m.end(1):]; nq_sync += 1
    tr[i] = v
json.dump(QLOG, open('quote_sync.json', 'w'), ensure_ascii=False, indent=0)
print('quoted names synced to their rows:', nq_sync, '| quote count mismatch (left):', nq_skip)

TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]|\|\|')
NUM = re.compile(r'\d+')
bad = {}
for i, v in tr.items():
    s = texts[i]
    if sorted(TAG.findall(s)) != sorted(TAG.findall(v)): bad[i] = 'tags'
    elif HAN.search(v): bad[i] = 'han-left'
    elif i not in FIXED and ORIGIN.get(i) == 'agent' and collections.Counter(NUM.findall(s)) - collections.Counter(NUM.findall(v)): bad[i] = 'numbers'
missing = [i for i in range(len(texts)) if i not in tr and not re.match(r'https?://', texts[i])]
print('translated', len(tr) - len(bad), 'of', len(texts), '| missing', len(missing), '| flagged (kept zh)', len(bad),
      dict(collections.Counter(bad.values())), '| origin', dict(collections.Counter(ORIGIN[i] for i in tr if i not in bad)))
json.dump({str(i): [r, texts[i], tr[i]] for i, r in bad.items()}, open('flagged.json', 'w'), ensure_ascii=False, indent=1)
json.dump([texts[i] for i in missing], open('missing.json', 'w'), ensure_ascii=False, indent=1)
for i in bad: del tr[i]
LEFT = collections.Counter()
def sub(s, where='?'):
    i = idx.get(s)
    if i is not None and i in tr: return tr[i]
    LEFT[where] += 1; return s

# --- Lua -----------------------------------------------------------------------------------------------------
STATS = collections.Counter()
# frontend: the mod rewrites the vanilla "侧重风格" (playstyle) label of carrier factions by matching the displayed
# Chinese text. Vietnamese build: look the vanilla label up by its loc key at runtime (works with NQ and our
# vi_fonts_fix overrides) and keep its "Lối chơi tập trung:" prefix + markup; only the playstyle name is ours.
PS = {'lt_chibi208': [('3k_main_faction_sun_jian', 'Giữ đất và cơ nghiệp'), ('3k_main_faction_liu_yan', 'Khoan chính, giữ đất'),
                      ('3k_dlc07_faction_liu_zhang', 'Khoan chính, giữ đất'), ('3k_main_faction_tao_qian', 'Cát cứ Thái Sơn'),
                      ('3k_main_faction_yuan_shao', 'Bộ tộc Nam Hung Nô'), ('3k_main_faction_kong_rong', 'Cát cứ một phương'),
                      ('3k_main_faction_yuan_shu', 'Cát cứ một phương'), ('3k_main_faction_zheng_jiang', 'Bộ tộc ngoài biên ải')],
      'lt_mingjiang280': [('3k_main_faction_zheng_jiang', 'Bộ tộc Tiên Ti')]}
def ps_table():
    out = ['local PLAYSTYLE_FIX = {   -- Việt hóa: {vanilla faction whose playstyle label is shown, our playstyle name}']
    for camp, rows in PS.items():
        out.append('\t%s = {' % camp)
        for fk, name in rows: out.append('\t\t{ "%s", "%s" },' % (fk, name))
        out.append('\t},')
    out.append('}')
    return '\n'.join(out) + '\n'
PS_FN = '''local function fix_playstyle()
	local m = PLAYSTYLE_FIX[base_of(current_campaign_key()) or ""]
	if not m then return end
	local u = core:get_ui_root()
	for _, id in ipairs(PLAYSTYLE_PATH) do
		u = u and child(u, id)
		if not u then return end
	end
	local t = u:GetStateText()
	if type(t) ~= "string" or t == "" then return end
	local function strip(s) return (string.gsub(string.gsub(s, "%[%[[^%]]*%]%]", ""), "%s+", "")) end
	local st = strip(t)
	for _, e in ipairs(m) do
		local v = loc_text("frontend_faction_leader_playstyles_localised_title_" .. e[1])
		if type(v) == "string" and strip(v) == st then
			local pre = string.match(v, "^(.*:%s*%[%[/b%]%]%[%[/col%]%]%s*)") or string.match(v, "^(.*:%s*)") or ""
			u:SetStateText(pre .. e[2])
			return
		end
	end
end
'''
def ft_post(d):
    a = d.index('local PLAYSTYLE_FIX = {'); b = d.index('\n}\n', a) + 3
    d = d[:a] + ps_table() + d[b:]
    a = d.index('local function fix_playstyle()'); b = d.index('\nend\n', a) + 5
    d = d[:a] + PS_FN + d[b:]
    assert 'local function loc_text(key)' in d[:a]
    STATS['playstyle'] += 1
    # Mod-conflict check vs Vietnamese text (2026-12-18): NQ Việt hóa ships Vietnamese rows for MTU, TUP and 名将复兴 keys.
    # The stock check (a) reads any non-ASCII text without CJK as "native Korean" (Vietnamese ạ/ế are UTF-8 C3/C6/E1 bytes),
    # so TUP counted as enabled, and (b) trusts any 名将复兴 text, so the start buttons were blocked for every NQ user.
    # Fix: hangul needs real Hangul lead bytes (EA-ED); Chinese-language mods need Han text, otherwise the hit is
    # treated like a translation's text ("nodb") unless the mod's data probe found it ("db").
    for a_, b_ in (
        ('\tif kind == "hangul" then return hi and not cjk end\n',
         '\tif kind == "hangul" then return hi and not cjk and kor end\n\tif kind == "han" then return cjk end\n'),
        ('\tlocal hi, letter, cjk = false, false, false\n', '\tlocal hi, letter, cjk, kor = false, false, false, false\n'),
        ('\t\tif b >= 227 and b <= 233 then cjk = true end\n',
         '\t\tif b >= 227 and b <= 233 then cjk = true end\n\t\tif b >= 234 and b <= 237 then kor = true end\n'),
        ('\tNATIVE = { mtu = "ascii", tup = "hangul" },',
         '\tNATIVE = { mtu = "ascii", tup = "hangul", wk = "han", ngc = "han", ming1644 = "han", rtz384 = "han", wsw218 = "han",\n'
         '\t\tningqiu = "han", jiuzhou = "han", rtzv2 = "han" },   -- Việt hóa: Chinese mods need Han text (Vietnamese = a translation)'),
        # after the stock decision: text in the wrong language for that mod (Vietnamese for English MTU / Korean TUP /
        # Chinese mods) is a translation's text unless the data probe already proved the mod ("db")
        ('\t\t\tconf[id] = how\n',
         '\t\t\tif how ~= "db" and how ~= "native" and CCDX.NATIVE[id] and not CCDX.native_text(CCDX.NATIVE[id], vals[id]) then\n'
         '\t\t\t\thow = "nodb"   -- Việt hóa\n\t\t\tend\n\t\t\tconf[id] = how\n'),
    ):
        assert d.count(a_) == 1, a_
        d = d.replace(a_, b_)
    STATS['ccd_vi'] += 1
    return d
LUA_POST = {'lt_frontend_timeline.lua': ft_post}
def lua(path):
    d = open(path, encoding='utf8', newline='').read()
    keep = decide(path, d)
    repl = {}
    for L, s in lua_strings_all(d):
        if L.start() not in keep: continue
        v = sub(s, 'lua')
        if v != s: repl[L.start()] = (L.end(), lua_requote(L, v)); STATS['lit'] += 1
    out = []; pos = 0
    for st in sorted(repl):
        en, r = repl[st]; out.append(d[pos:st]); out.append(r); pos = en
    out.append(d[pos:]); d = ''.join(out)
    fn = LUA_POST.get(os.path.basename(path))
    if fn: d = fn(d)
    return d.encode('utf8')
XT = re.compile(r'\btext="([^"]*)"')
def xml(path):
    d = open(path, encoding='utf8', newline='').read()
    def r(m):
        s = m.group(1)
        if not HAN.search(s): return m.group(0)
        v = sub(s, 'xml')
        return 'text="' + (escape(v, {'"': '&quot;'}) if v != s else s) + '"'
    return XT.sub(r, d).encode('utf8')

cuf = []
if fonts:
    _, ents = pack.read_pack(FONT_PACK)
    cuf = [(e[0], pack.get(FONT_PACK, e)) for e in ents if e[0].endswith('.cuf')]; assert len(cuf) == 86, len(cuf)

os.makedirs(OUT, exist_ok=True)
NAME_OUT = 'butian_vi.pack'
root = 'src/main'; files = []
HEDGE = 'text\\' + '!' * 20 + 'vi_'
for f in sorted(glob.glob(root + '/script/**/*.lua', recursive=True)):
    if dormant(f): continue
    data = lua(f)
    if data != open(f, 'rb').read(): files.append((os.path.relpath(f, root).replace('/', '\\'), data))
for f in sorted(glob.glob(root + '/ui/**/*.xml', recursive=True)):
    files.append((os.path.relpath(f, root).replace('/', '\\'), xml(f)))
front = []
for f in sorted(glob.glob(root + '/text/**/*.loc', recursive=True)):
    rel = os.path.relpath(f, root).replace('/', '\\')
    rows = pack.read_loc(open(f, 'rb').read())
    if dormant(f):   # dormant start date: only its frontend timeline rows, in a hedge file
        front += [(k, sub(t, 'front'), tt) for k, t, tt in rows if k.startswith(FRONT_KEYS) and HAN.search(t)]
        continue
    out_rows = []
    for k, t, tt in rows:
        if HAN.search(t) and not dormant_key(k): t = sub(t, os.path.basename(f))
        elif HAN.search(t) and (idx.get(t) in tr): t = sub(t)     # dormant-only row whose text is shared with in-scope rows
        out_rows.append((k, t, tt))
    out_rows = efx.fix_rows(out_rows, rows)
    data = pack.write_loc(out_rows)
    files.append((rel, data))
    # priority hedge: 20 '!' outranks every other loc (the mod's own, NQ's text\000_*); relative order kept
    files.append((HEDGE + rel[len('text\\'):].replace('\\', '_'), data))
if front: files.append((HEDGE + 'db_lt_frontend_dormant.loc', pack.write_loc(front)))
out = os.path.join(OUT, NAME_OUT)
pack.write_pack(out, files + cuf)
print(NAME_OUT, len(files) + len(cuf), 'files | lua literals translated', STATS['lit'], '| playstyle patch', STATS['playstyle'],
      '| dormant frontend rows', len(front), '| strings left in Chinese by file', dict(LEFT.most_common(12)))
