"""One spelling per name inside each zh->vi project.
Names = short all-Han source strings (2-4 chars) whose own Vietnamese row is one capitalised syllable per char.
For every string whose Chinese contains such a name, find the capitalised n-syllable span in the Vietnamese whose
syllables are Hán Việt readings of those chars; count the spellings and pick the majority (tie: the name row).
Output names_fix.json {project: {zh: {"to": canonical, "from": {variant: count}}}}.
apply(p, src, vi) rewrites variants of names present in src (longest names first).
usage: python3 -I tools/names.py"""
import json, re, os, collections, unicodedata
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
    json.dump(res, open(f'{W}/names_fix.json', 'w'), ensure_ascii=False, indent=0)


_FIX = None
# one reading per surname inside a project (majority of the project; translation_bench rules for 曾/任/段/长孙)
SURNAME = {'307': [('吕', r'L[ãữ]', 'Lã')], '384': [('吕', r'L[ãữ]', 'Lã'), ('长孙', r'Tr[ưườ]+ng Tôn', 'Trưởng Tôn'), ('段', r'Đo[ạà]n', 'Đoàn')],
           'hx25': [('吕', r'L[ãữ]', 'Lữ')], 'ming': [('吕', r'L[ãữ]', 'Lã'), ('曾', r'T[ăằ]ng', 'Tăng')]}
KEEP_LA = re.compile(r'Lã (Bất Vi|Vọng|thị)')
def apply(p, src, vi):
    global _FIX
    if _FIX is None: _FIX = json.load(open(f'{W}/names_fix.json'))
    for zh, pat, to in SURNAME.get(p, ()):
        if zh in src:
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
