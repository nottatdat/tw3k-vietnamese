"""Merge pre-pass + accepted worker rewrites + lead fixes into
  nq_final.json {loc key: new vi}  (every row whose text differs from NQ)
  nq_map.json   {old NQ vi: new vi} (only NQ strings that got one new form for all their rows)
Lead fixes: fixes.json {unit id | loc key: vi}; post.json-style regex rules in post_rules.json [[pattern, repl], ...]
applied to every final text (term slips found in spot checks).
usage: python3 -I tools/merge.py"""
import json, os, re, glob, collections
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = json.load(open(f'{N}/base.json'))
pre = json.load(open(f'{N}/pre.json'))
units = json.load(open(f'{N}/units.json'))
acc = {}
for f in sorted(glob.glob(f'{N}/accepted/c*.json')): acc.update(json.load(open(f)))
fixes = json.load(open(f'{N}/fixes.json')) if os.path.exists(f'{N}/fixes.json') else {}
rules = [(re.compile(p), r) for p, r in json.load(open(f'{N}/post_rules.json'))] if os.path.exists(f'{N}/post_rules.json') else []
# term_rules.json [[en regex, vi regex, repl, old-NQ regex or ""]]: worker term slips, applied to worker texts only
trules = [(re.compile(a), re.compile(v), r, re.compile(o) if o else None) for a, v, r, o in json.load(open(f'{N}/term_rules.json'))] if os.path.exists(f'{N}/term_rules.json') else []
umap = {u['id']: u for u in units}
nfix = collections.Counter()
for uid, v in list(acc.items()):
    u = umap.get(uid)
    if not u: continue
    for a, vr, r, o in trules:
        if a.search(u['en']) and (o is None or o.search(u['vi'])):
            v2 = vr.sub(r, v)
            if v2 != v: nfix[r] += 1; v = v2
    # keep NQ's initial capital (labels): a worker text starting lower-case where NQ started upper-case
    o0 = u['vi'].lstrip(); v0 = v.lstrip()
    if o0[:1].isupper() and v0[:1].islower() and not u['en'].lstrip()[:1].islower() and not o0.startswith(('[[', '{{', '%')):
        i = len(v) - len(v0); v = v[:i] + v0[:1].upper() + v0[1:]; nfix['capital'] += 1
    acc[uid] = v
cur = {k: pre.get(k, v[2]) for k, v in b.items()}
src = collections.Counter()
for u in units:
    v = fixes.get(u['id'], acc.get(u['id']))
    if v is None: continue
    for k in u['keys']: cur[k] = v; src['worker' if u['id'] not in fixes else 'lead'] += 1
for k, v in fixes.items():
    if k in cur: cur[k] = v; src['lead-key'] += 1
for k in cur:
    if rules and not k.startswith('names_'):
        v = cur[k]
        for p, r in rules: v = p.sub(r, v)
        cur[k] = v
# canon audit (2026-12-18): names whose canon spelling changed (canon_changes.json, canon_fix.json, i/y rule) are
# rewritten in running text: the previous canon form and NQ's other spellings of that name, in rows whose Chinese
# contains it (workers were hinted the previous canon form); names_name rows follow pre.json, plus per-key _rows overrides.
CHG = json.load(open(f'{N}/canon_changes.json')) if os.path.exists(f'{N}/canon_changes.json') else {}
if CHG:
    meta = json.load(open(f'{N}/canon_meta.json'))
    CN = {z: m['vi'] for z, m in meta.items()}
    W_ = r'[^\W\d_]'
    def caps(f): return all(x[:1].isupper() for x in f.split())
    VAR = {}
    for z, (old, new) in CHG.items():
        if len(z) < 2: continue
        m = meta[z]; n = len(new.split())
        vs = {old} | set(m['forms']) | set(m['text'])
        VAR[z] = sorted({f for f in vs if f != new and len(f.split()) == n and caps(f) and f.lower() != new.lower()}, key=len, reverse=True)
    byf = collections.defaultdict(list)
    for z in sorted(VAR, key=len, reverse=True): byf[z[0]].append(z)
    allz = collections.defaultdict(list)
    for z in sorted((z for z in CN if len(z) >= 2), key=len, reverse=True): allz[z[0]].append(z)
    ntx = collections.Counter()
    for k in cur:
        zh = b[k][1]
        if not zh or k.startswith('names_'): continue
        found = [z for i, ch in enumerate(zh) for z in byf.get(ch, ()) if zh.startswith(z, i)]
        if not found: continue
        others = {CN[z].lower() for i, ch in enumerate(zh) for z in allz.get(ch, ()) if zh.startswith(z, i)}
        v = cur[k]
        for z in sorted(set(found), key=len, reverse=True):
            new = CN[z]
            for f in VAR[z]:
                if f.lower() in others: continue      # another name in this row really is spelled f
                for a, r in ((f, new), (f.upper(), new.upper())):
                    v2 = re.sub(r'(?<!' + W_ + ')' + re.escape(a) + r'(?!' + W_ + ')', r.replace('\\', '\\\\'), v)
                    if v2 != v: v = v2; ntx[z] += 1
        cur[k] = v
    # previous canon forms that are nobody's name now: rewritten in every row (rows with no Chinese, other wordings)
    CV = collections.Counter(v.lower() for v in CN.values())
    GA = {old: CN[z] for z, (old, new) in CHG.items() if len(z) >= 2 and len(old.split()) >= 2 and not CV[old.lower()]}
    for k in cur:
        if k.startswith('names_'): continue
        v = cur[k]
        for a0, to in GA.items():
            if a0.lower() not in v.lower(): continue
            for a, r in ((a0, to), (a0.upper(), to.upper())):
                v2 = re.sub(r'(?<!' + W_ + ')' + re.escape(a) + r'(?!' + W_ + ')', r, v)
                if v2 != v: v = v2; ntx['*' + a0] += 1
        cur[k] = v
    ROWS = json.load(open(f'{N}/canon_fix.json')).get('_rows', {}) if os.path.exists(f'{N}/canon_fix.json') else {}
    for k, d in ROWS.items():
        if k in cur: cur[k] = d['vi']
    print('canon audit: running-text name fixes', sum(ntx.values()), 'rows-by-name', dict(ntx.most_common(25)), '| key overrides', len(ROWS))
final = {k: v for k, v in cur.items() if v != b[k][2]}
json.dump(dict(sorted(final.items())), open(f'{N}/nq_final.json', 'w'), ensure_ascii=False, indent=0)
by = collections.defaultdict(set)
for k, (en, zh, vi) in b.items(): by[vi].add(cur[k])
nq_map = {old: next(iter(s)) for old, s in by.items() if len(s) == 1 and next(iter(s)) != old}
amb = sum(1 for old, s in by.items() if len(s) > 1)
json.dump(dict(sorted(nq_map.items())), open(f'{N}/nq_map.json', 'w'), ensure_ascii=False, indent=0)
print('term rule fixes', dict(nfix)); print('final rows changed', len(final), 'of', len(b), '| from', dict(src), '| nq_map', len(nq_map), 'ambiguous NQ strings', amb)
