"""Compute the restyled Vietnamese for every project string and write per-project override files:
final/<p>.json = {source string: new vi}  (307, 384, hx25, 190e: read by each build.py)
final/ming.json = {old vi: new vi}          (Ming: applied to the released packs with tools/patch_pack.py)
Steps per string (only our translations; NQ text is never touched):
 1. short strings: whole-string polish (polish/*.out.json);
 2. long strings: phrase windows (windows/*.out.json), then drop-in term swaps (terms.json, single-form, not win);
 3. one spelling per name (names_fix.json);
 4. renamed labels propagate into longer strings of the same project whose source contains the label's source.
Every change is validated: same digit-runs / %x / [[..]] / {{..}} / \\n tokens, no Han; failures keep the old vi.
usage: python3 -I tools/finalize.py"""
import json, re, os, sys, glob, collections, unicodedata
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, 'tools'))
import names as N
nfc = lambda s: unicodedata.normalize('NFC', s)
rows = json.load(open(f'{W}/corpus.json'))
terms = json.load(open(f'{W}/terms.json'))
# 1. polish
pol = {}
idx = json.load(open(f'{W}/polish/index.json')) if os.path.exists(f'{W}/polish/index.json') else []
for f in sorted(glob.glob(f'{W}/polish/p*.out.json')):
    for k, v in json.load(open(f)).items():
        if int(k) < len(idx): pol[idx[int(k)]] = nfc(v)
# 2. windows + drop-ins
win = {}
for f in sorted(glob.glob(f'{W}/windows/w*.out.json')):
    src = json.load(open(f.replace('.out', '')))
    m = {str(e['id']): e['old'] for e in src}
    for k, v in json.load(open(f)).items():
        if k in m and v and v != m[k]: win[m[k]] = nfc(v)
wins = sorted(win.items(), key=lambda x: -len(x[0]))
drops = {hv: d['to'] for hv, d in terms.items() if '/' not in d['to'] and not d.get('win')}
rx = re.compile(r'(?<![\w])(' + '|'.join(r'\s+'.join(map(re.escape, hv.split())) for hv in sorted(drops, key=len, reverse=True)) + r')(?![\w])', re.I) if drops else None
dl = {' '.join(h.lower().split()): t for h, t in drops.items()}
def case(src, rep):
    if src.isupper() and len(src) > 1: return rep.upper()
    if ' ' in src.strip() and all(w[:1].isupper() for w in src.split()): return ' '.join(w[:1].upper() + w[1:] for w in rep.split(' '))
    if src[:1].isupper(): return rep[:1].upper() + rep[1:]
    return rep
SRC = ['']
# sources where the term's Chinese is part of another word
NOT_IN = {'giáo sĩ': ['传教士', '教士会', '天主', '耶稣'], 'tiên nhân': ['仙人'], 'các thần': ['诸臣'], 'bộ quân': ['全部'], 'công tự': ['公序良俗']}
# rank titles of the tribal ladders: capitalised = the rank itself (kept as in the rank labels); lowercase = prose 'chieftain'
RANKS = {'bộ soái', 'cừ soái', 'hào soái', 'di soái'}
dz = {' '.join(h.lower().split()): terms[h].get('zh') or [] for h in drops}
def _zh_ok(hv):  # the term's Chinese must be in the source (官氏志 is not 关市 although both read "quan thị")
    zs = dz.get(' '.join(hv.lower().split()))
    if any(x in SRC[0] for x in NOT_IN.get(' '.join(hv.lower().split()), ())): return False
    return not zs or not HAN.search(SRC[0]) or any(z in SRC[0] for z in zs)
def long_fix(v):
    for a, b in wins:
        if a in v: v = v.replace(a, b)
    # a match with every syllable capitalised is a name (Bắc Địa, Chu Sư...): leave it
    if rx: v = rx.sub(lambda m: m.group(0) if (' ' in m.group(0) and all(w[:1].isupper() for w in m.group(0).split())) or (m.group(0)[:1].isupper() and ' '.join(m.group(0).lower().split()) in RANKS)
                      else case(m.group(0), dl[' '.join(m.group(0).lower().split())]) if _zh_ok(m.group(0)) else m.group(0), v)
    return v
TOK = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|%[+-]?[a-zA-Z0-9%]|\\n|\n|[0-9]+')
HAN = re.compile('[㐀-鿿\U00020000-\U0003FFFF]')
DUP = re.compile(r'(?<![\w])((?:[\w]+ ){0,2}[\w]+) \1(?![\w])', re.I)
def dedup(v0, v):  # "kỵ binh kỵ binh ngựa giáp": collapse repeats that our substitutions created
    return DUP.sub(lambda m: m.group(1) if m.group(0).lower() not in v0.lower() else m.group(0), v)
def valid(old, new):
    return collections.Counter(TOK.findall(old)) == collections.Counter(TOK.findall(new)) and \
        (bool(HAN.search(new)) <= bool(HAN.search(old))) and new.strip() != ''
_U = 'A-ZĐÂĂÊÔƠƯÁÀẢÃẠẤẦẨẪẬẮẰẲẴẶÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ'
NAMERUN = re.compile(r'(?<![\w])[%s][^\W\d_]*(?:[ -][%s][^\W\d_]*)+(?![\w])' % (_U, _U))
def _iyrun(m):   # Tý / Tỵ stay: the earthly branches are spelt that way (Giáp Tý, Quý Tỵ), also 神臂 Thần Tý
    return ' '.join(w if w in ('Tý', 'Tỵ', 'TÝ', 'TỴ') else N._iy(w) for w in m.group(0).split(' '))
LABEL = re.compile(r'(onscreen_name|localised_name|_title_|localised_title|_name_)')
RENAMES = json.load(open(f'{W}/renames.json')) if os.path.exists(f'{W}/renames.json') else {}
os.makedirs(f'{W}/final', exist_ok=True)
stats = {}; BAD = []
NQVI = {unicodedata.normalize('NFC', v) for v in json.load(open(f'{W}/nq_rows.json')).values() if len(v) > 3}
# NQ review (2026-12-18, nq/): text we copied from NQ Việt hóa now follows the reviewed base-game text.
# Key level first: the source (vanilla zh or en) + the old NQ text identify the vanilla rows; their reviewed text
# (nq_final.json, else NQ unchanged) wins by majority. Else nq_map.json {old NQ vi: new vi} (unambiguous strings only).
_NQ = os.path.join(W, 'nq')
NQMAP = json.load(open(f'{_NQ}/nq_map.json')); NQFIN = json.load(open(f'{_NQ}/nq_final.json'))
REV = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for _k, (_en, _zh, _v) in json.load(open(f'{_NQ}/base.json')).items():
    if not _v: continue
    _v = nfc(_v); _n = nfc(NQFIN.get(_k, _v))
    if _zh: REV[nfc(_zh)][_v][_n] += 1
    if _en: REV[nfc(_en)][_v][_n] += 1
REVSET = {nfc(v) for v in NQFIN.values()}
def nq_review(src, vi):
    d = REV.get(src)
    if d and vi in d: return d[vi].most_common(1)[0][0]
    if vi in NQMAP: return nfc(NQMAP[vi])
    if vi in REVSET: return vi
    return None
for p in ('307', '384', 'hx25', '190e', 'ming'):
    rs = [r for r in rows if r['p'] == p]
    new = {}; why = collections.Counter(); bad = 0
    for r in rs:
        nv = nq_review(r['src'], r['vi'])
        if nv is not None:   # base-game (NQ) wording: the reviewed base-game text, our name rules on top
            v = N.apply(p, r['src'], nv) if p != '190e' else nv
            if v != r['vi']:
                if valid(r['vi'], v) or (v != nv and valid(r['vi'], nv)): new[r['src']] = v if valid(r['vi'], v) else nv; why['nq'] += 1
                else: bad += 1; BAD.append((p, r['vi'], v))
            continue
        if r['vi'] in NQVI: continue  # exact base-game (NQ) wording reused via TM: keep it identical to the base game
        v0 = r['vi']; v = pol.get(v0)
        SRC[0] = r['src']
        if v is None: v = long_fix(v0) if len(v0) > 100 else v0
        if p != '190e': v = N.apply(p, r['src'], v)
        v = dedup(v0, v)
        if '\\n' in v0 and '\n' not in v0: v = v.replace('\n', '\\n')   # polish output used real line breaks
        if v != v0:
            if valid(v0, v): new[r['src']] = v; why['pol' if v0 in pol else 'long']+= 1
            else: bad += 1; BAD.append((p, v0, v))
    # 4. propagate renamed labels (multi-word, >= 6 chars) into strings whose source contains the label's source
    ren = {}
    for r in rs:
        v0 = r['vi']; v = new.get(r['src'])
        if v and len(v0) >= 6 and ' ' in v0 and len(v0) <= 40 and (LABEL.search(r['ctx']) or re.fullmatch(r'[㐀-鿿]{2,8}', r['src'])):
            ren[r['src']] = (v0, v)
    if ren:
        keys = sorted(ren, key=len, reverse=True); prop = 0
        for r in rs:
            s = r['src']
            if s in ren: continue
            v = new.get(s, r['vi']); v1 = v
            for k in keys:
                if k in s and ren[k][0] in v1: v1 = v1.replace(ren[k][0], ren[k][1])
            if v1 != v and valid(r['vi'], v1): new[s] = v1; prop += 1
        why['propagated'] = prop
    # 5. lead renames (renames.json), project-wide, last word
    for key, old, to, *_tag in RENAMES.get(p, ()):   # key 're:<regex>' = regex on the source (DOTALL)
        orx = re.compile(r'(?<![\w])(' + old + r')(?![\w])', re.I)
        krx = re.compile(key[3:], re.S) if key.startswith('re:') else None
        for r in rs:
            if (not krx.search(r['src'])) if krx else key.lower() not in r['src'].lower(): continue
            v = new.get(r['src'], r['vi']); v1 = orx.sub(lambda m: case(m.group(0), to), v)
            if v1 != v and valid(r['vi'], v1): new[r['src']] = v1; why['renamed'] += 1
    # 6. frontend labels as in the reviewed base game (nq/, 2026-12-18): 侧重风格： Lối chơi tập trung, 初始难度： Khởi đầu
    for r in rs:
        for z, lab in (('侧重风格：', 'Lối chơi tập trung: '), ('初始难度：', 'Khởi đầu: ')):
            if r['src'].startswith(z):
                v = new.get(r['src'], r['vi']); v1 = lab + re.sub(r'^[^:：\[]{1,40}[:：]\s*', '', v, count=1)
                if v1 != v and valid(r['vi'], v1): new[r['src']] = v1; why['label'] += 1
    # 7. i/y in names (owner rule, nq/DECISIONS.md): every run of 2+ capitalised syllables (Chu Tế Hi -> Chu Tế Hy)
    if p != '190e':
        for r in rs:
            v = new.get(r['src'], r['vi']); v1 = NAMERUN.sub(_iyrun, v)
            if v1 != v and valid(r['vi'], v1): new[r['src']] = v1; why['iy'] += 1
    vi0 = {r['src']: r['vi'] for r in rs}
    for k in list(new):
        d = dedup(vi0[k], new[k])
        if d != new[k] and valid(vi0[k], d): new[k] = d
    if p == 'ming':
        out = {}
        for r in rs:
            if r['src'] in new: out[r['vi']] = new[r['src']]
        json.dump(out, open(f'{W}/final/ming.json', 'w'), ensure_ascii=False, indent=0)
    else:
        json.dump(new, open(f'{W}/final/{p}.json', 'w'), ensure_ascii=False, indent=0)
    stats[p] = {'changed': len(new), **why, 'rejected': bad}
    print(p, stats[p])
json.dump(BAD, open(f'{W}/final/rejected.json', 'w'), ensure_ascii=False, indent=0)
