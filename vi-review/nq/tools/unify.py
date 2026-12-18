"""Unify short labels: rows with the SAME English (exact, case-sensitive, <= 6 words, no markup, not ending in . ! ?) that
ended with different Vietnamese get the majority form, when the majority holds >= 2/3 of the rows
(and >= 3 rows). Writes key-level overrides into fixes.json (only with --apply); prints every group.
Groups listed in unify_skip.json are never touched; if unify_only.json exists, only its groups are
(hand-picked from a dry run: same-English labels whose forms differ only in wording, not in context).
Run after merge.py; then run merge.py again.
usage: python3 -I tools/unify.py [--apply]"""
import json, os, re, sys, collections
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = json.load(open(f'{N}/base.json'))
pre = json.load(open(f'{N}/pre.json'))
fin = json.load(open(f'{N}/nq_final.json'))
fx = json.load(open(f'{N}/fixes.json'))
skip = set(json.load(open(f'{N}/unify_skip.json'))) if os.path.exists(f'{N}/unify_skip.json') else set()
only = set(json.load(open(f'{N}/unify_only.json'))) if os.path.exists(f'{N}/unify_only.json') else None   # hand-picked groups
force = json.load(open(f'{N}/unify_force.json')) if os.path.exists(f'{N}/unify_force.json') else {}   # lead-chosen form
apply = '--apply' in sys.argv
g = collections.defaultdict(dict)
for k, (en, zh, vi) in b.items():
    if not en or k.startswith('names_') or (re.search(r'[\[{%#|\n]', en) and not (only and en.strip() in only)): continue
    e = en.strip()
    if only is None or e not in only:   # hand-picked groups may be longer descriptive lines
        if not (1 <= len(e.split()) <= 6) or not re.search(r'[A-Za-z]', e): continue
        if re.search(r'[.!?"]$', e): continue   # speech / sentences vary by speaker: labels only
    v = fin.get(k, pre.get(k, vi))
    if not v: continue
    g[e][k] = v
n = groups = 0
for e, kv in sorted(g.items(), key=lambda x: -len(x[1])):
    c = collections.Counter(v.strip() for v in kv.values())
    if len(c) < 2 or e in skip or (only is not None and e not in only): continue
    top, m = c.most_common(1)[0]
    if e not in force and (m * 3 < 2 * len(kv) or len(kv) < 3): continue
    top = force.get(e, top)
    groups += 1
    print(f'{len(kv)}\t{e}\t=> {top}\t|| ' + ' | '.join(f'{v} ({x})' for v, x in c.most_common()[1:]))
    if apply:
        for k, v in kv.items():
            if v.strip() != top:
                lead = v[:len(v) - len(v.lstrip())]; trail = v[len(v.rstrip()):]
                fx[k] = lead + top + trail; n += 1
if apply: json.dump(fx, open(f'{N}/fixes.json', 'w'), ensure_ascii=False, indent=1)
print(f'# groups {groups}, rows set {n}', file=sys.stderr)
