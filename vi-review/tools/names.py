"""One spelling per name inside each zh->vi project.
Names = short all-Han source strings (2-4 chars) whose own Vietnamese row is one capitalised syllable per char.
For every string whose Chinese contains such a name, find the capitalised n-syllable span in the Vietnamese whose
syllables are Hán Việt readings of those chars; count the spellings and pick the majority (tie: the name row).
Output names_fix.json {project: {zh: {"to": canonical, "from": {variant: count}}}}.
apply(p, src, vi) rewrites variants of names present in src (longest names first).
usage: python3 -I tools/names.py"""
import json, re, os, sys, collections, unicodedata
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HV = None
NAME = re.compile(r'^[㐀-鿿]{2,4}$')
UPW = r"[^\W\d_][^\W\d_]*"


def _hv():
    global HV
    if HV is None: HV = {c: set(v) for c, v in json.load(open(f'{W}/hv_full.json')).items()}
    return HV


def spans(zh, vi, canon):
    """capitalised syllable spans of len(zh) matching the readings of zh (or the canonical syllables)"""
    hv = _hv(); n = len(zh); cs = [x.lower() for x in canon.split()]
    toks = list(re.finditer(UPW, vi)); out = []
    for i in range(len(toks) - n + 1):
        seg = toks[i:i + n]
        if not all(t.group(0)[:1].isupper() for t in seg): continue
        # tokens must be adjacent (only spaces or a hyphen between)
        if any(vi[seg[k].end():seg[k + 1].start()] not in (' ', '-') for k in range(n - 1)): continue
        ok = all(t.group(0).lower() in hv.get(c, ()) or t.group(0).lower() == cs[k] for k, (t, c) in enumerate(zip(seg, zh)))
        if ok: out.append((seg[0].start(), seg[-1].end(), vi[seg[0].start():seg[-1].end()]))
    return out


def build():
    rows = json.load(open(f'{W}/corpus.json'))
    res = {}
    for p in ('307', '384', 'hx25', 'ming'):
        rs = [r for r in rows if r['p'] == p]
        names = {}
        for r in rs:
            v = unicodedata.normalize('NFC', r['vi']).strip()
            if NAME.match(r['src']) and len(v.split()) == len(r['src']) and all(x[:1].isupper() for x in v.split()):
                names[r['src']] = v
        forms = collections.defaultdict(collections.Counter)
        for zh, v in names.items(): forms[zh][v] += 1
        byfirst = collections.defaultdict(list)
        for zh in sorted(names, key=len, reverse=True): byfirst[zh[0]].append(zh)
        for r in rs:
            s = r['src']
            if s in names: continue
            found = set()
            for i, ch in enumerate(s):
                for zh in byfirst.get(ch, ()):
                    if s.startswith(zh, i): found.add(zh)
            for zh in found:
                for _, _, f in spans(zh, r['vi'], names[zh]): forms[zh][f] += 1
        fix = {}
        for zh, c in forms.items():
            if len(c) < 2: continue
            top = c.most_common()
            best = top[0][0]
            if len(top) > 1 and top[0][1] == top[1][1] and names[zh] in (top[0][0], top[1][0]): best = names[zh]
            bs = best.lower().split()
            def close(f):  # same syllable order, at most half the syllables differ (min 1)
                fs = f.lower().split()
                return len(fs) == len(bs) and sum(a != b for a, b in zip(fs, bs)) <= max(1, len(bs) // 2)
            var = {f: n for f, n in c.items() if f != best and f.lower() != best.lower() and close(f)}
            if var: fix[zh] = {'to': best, 'from': var}
        # i/y in name syllables (owner: nq/DECISIONS.md i/y rule): also names that have no other spelling in the project
        for zh, v in names.items():
            if zh not in fix and _iy(v) != v: fix[zh] = {'to': _iy(v), 'from': {v: 1}}
        res[p] = fix
        print(p, 'names', len(names), '| with variant spellings', len(fix), '| variant occurrences', sum(sum(x['from'].values()) for x in fix.values()))
    # lead overrides (names_lead.json): force the canonical form; every other close spelling becomes a variant
    lead = json.load(open(f'{W}/names_lead.json')) if os.path.exists(f'{W}/names_lead.json') else {}
    for p, m in lead.items():
        for zh, to in m.items():
            d = res[p].setdefault(zh, {'to': to, 'from': {}})
            old = d['to']; d['to'] = to
            if old != to: d['from'][old] = d['from'].get(old, 0) + 1
            d['from'].pop(to, None)
    # place fixes of the 2026-12-18 geo check (geo/pack_fixes.json): their old spellings stay variants on a rebuild
    gp = json.load(open(f'{W}/geo/pack_fixes.json')) if os.path.exists(f'{W}/geo/pack_fixes.json') else {}
    for p, m in gp.items():
        if p not in res: continue
        for zh, g in m.items():
            if zh not in lead.get(p, {}): continue
            d = res[p].setdefault(zh, {'to': g['to'], 'from': {}})
            for f in g['from']:
                if f != d['to']: d['from'].setdefault(f, 1)
    # surname rules (owner decision 2026-12-18) win over a project's majority spelling: 段干 Đoàn Can, 吕好问 Lã Hiếu Vấn
    for p, fx in res.items():
        for zh, d in fx.items():
            to = d['to']
            for z, pat, rep in SURNAME.get(p, ()):
                if re.search(z, zh): to = re.sub(r'(?<![\w])' + pat + r'(?= [A-ZĐÂĂÊÔƠƯ])', rep, to)
            to = _iy(to)
            if to != d['to']: d['from'][d['to']] = d['from'].get(d['to'], 0) + 1; d['to'] = to; d['from'].pop(to, None)
    json.dump(res, open(f'{W}/names_fix.json', 'w'), ensure_ascii=False, indent=0)


sys.path.insert(0, os.path.join(W, 'nq', 'tools'))
from build_canon_lib import iy as _iy   # i/y per syllable in capitalised words (NQ majority; canon audit 2026-12-18)
_FIX = None
# one reading per surname inside a project (majority of the project; translation_bench rules for 曾/任/段/长孙)
# Owner decision 2026-12-18 (NQ review): 吕 Lã, 长孙 Trưởng Tôn, 段 Đoàn, 任 Nhậm, 曾 Tăng in EVERY project (hx25 was Lữ).
# The zh entry is a regex: the surname character, not the common words that contain it.
_ALL = [('吕', r'L[ãữ]', 'Lã'), ('长孙', r'Tr[ưườ]+ng Tôn', 'Trưởng Tôn'),
        ('(?<![阶片手分地路身])段(?![落])', r'Đo[ạà]n(?! (?:Tuyệt|Trường|Đầu|Cuối))', 'Đoàn'),
        ('(?<![担责信主就上出兼升继历调放委赴留新前现首胜重大在到连接充专])任(?![务命期职何意用免由凭内上满性])', r'Nhi[ệ]m(?! (?:Vụ|Kỳ|Mệnh|Chức))', 'Nhậm'),
        ('曾(?![经祖孙])', r'T[ăằ]ng(?! (?:Tổ|Tôn))', 'Tăng')]
SURNAME = {'307': _ALL, '384': _ALL, 'hx25': _ALL, 'ming': _ALL}
KEEP_LA = re.compile(r'Lã (Bất Vi|Vọng|thị)')
def apply(p, src, vi):
    global _FIX
    if _FIX is None: _FIX = json.load(open(f'{W}/names_fix.json'))
    for zh, pat, to in SURNAME.get(p, ()):
        if re.search(zh, src):
            vi = re.sub(r'(?<![\w])' + pat + r'(?= [A-ZĐÂĂÊÔƠƯ])', lambda m: m.group(0) if KEEP_LA.match(vi, m.start()) else to, vi)
    fx = _FIX.get(p, {})
    if not fx: return vi
    for zh in sorted((z for z in fx if z in src), key=len, reverse=True):
        to = fx[zh]['to']; frm = fx[zh]['from']
        for a, b, f in reversed(spans(zh, vi, to)):
            if f in frm: vi = vi[:a] + to + vi[b:]
    return vi


if __name__ == '__main__':
    build()
    fx = json.load(open(f'{W}/names_fix.json'))
    for p in fx:
        for zh, d in list(fx[p].items())[:8]: print(' ', p, zh, '→', d['to'], d['from'])
