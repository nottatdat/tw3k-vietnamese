"""canon_names.json: {zh: vi} for every vanilla 3K person, place, faction and title name.
Base = vanilla simplified Chinese (local_cn) aligned by key with NQ Viet hoa (base.json), then OUR decisions:
  - surname rules (vi-review/tools/names.py SURNAME): 吕 Lã (except 吕不韦/吕望/吕尚),
    长孙 Trưởng Tôn, 段 Đoàn, 任 Nhậm, 曾 Tăng;
  - names_lead.json and names_fix.json 'to' forms of the 307/384 sets when the zh is a vanilla name;
  - person names whose NQ table form is not a Hán Việt reading of its chars: another NQ form that reads right
    (table rows first, then running text), else rebuilt from NQ's single-char name rows;
  - ties between NQ's own table forms: the form using each char's majority reading.
  - MANUAL below: lead rulings.
  - canon_fix.json (2026-12-18 audit), the i/y rule, faction names from the reviewed final rows (see the block at the end).
Writes canon_names.json, canon_meta.json {zh: {vi, cat, nq, forms, text, rule}} and name_clashes.tsv.
usage: python3 -I tools/build_canon.py"""
import json, re, os, collections, unicodedata
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.dirname(N)
b = json.load(open(f'{N}/base.json'))
HV = {c: set(v) for c, v in json.load(open(f'{R}/hv_full.json')).items()}
HV2 = {c: set(v) for c, v in json.load(open(f'{R}/hv.json')).items()}
HAN = re.compile(r'^[㐀-鿿]+$')
HANX = re.compile(r'[㐀-鿿]')
UPW = re.compile(r"[^\W\d_]+")
nfc = lambda s: unicodedata.normalize('NFC', s).strip()
MANUAL = {'士燮': 'Sĩ Nhiếp', '燮': 'Nhiếp', '蓟': 'Kế', '孙尚香': 'Tôn Thượng Hương', '梇栋': 'Lộng Đống'}   # lead rulings

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_canon_lib import yi, rd, reads, spans, EXTRA, BAD

forms = collections.defaultdict(collections.Counter)   # zh -> Counter(vi) from name tables
PRI = {'person': 0, 'place': 1, 'faction': 2, 'title': 3}
cat = {}
def add(zh, vi, c):
    zh = zh.replace('·', ''); vi = nfc(vi)
    if not zh or not vi or not HAN.match(zh) or HANX.search(vi): return
    forms[zh][vi] += 1
    if zh not in cat or PRI[c] < PRI[cat[zh]]: cat[zh] = c

TABLES = [('names_name_', 'person'), ('land_units_onscreen_name_', 'person'),
          ('political_parties_name_localised_', 'person'),
          ('regions_onscreen_', 'place'), ('provinces_onscreen_', 'place'), ('start_pos_settlements_onscreen_name_', 'place'),
          ('regions_battle_name_', 'place'), ('campaign_battle_presets_onscreen_name_', 'place'),
          ('campaign_areas_of_interest_title_', 'place'),
          ('factions_screen_name_', 'faction'), ('factions_screen_adjective_', 'faction'),
          ('campaign_group_faction_cosmetic_overrides_name_', 'faction'),
          ('ministerial_positions_strings_on_screen_', 'title'), ('frontend_faction_leaders_localised_subtitle_', 'title'),
          ('effect_bundles_localised_title_3k_dlc04_bundle_faction_rank_', 'title')]
def capsyl(v, n):
    s = v.replace('-', ' ').split()
    return len(s) == n and all(x[:1].isupper() for x in s)
for k, (en, zh, vi) in b.items():
    if not zh or not en: continue
    for p, c in TABLES:
        if not k.startswith(p): continue
        if p == 'land_units_onscreen_name_' and '_hero_' not in k and '_generic_' not in k: break
        if p == 'political_parties_name_localised_' and not k.endswith('_ruler'): break
        if c == 'title' and '_description' in k: break
        if p == 'ministerial_positions_strings_on_screen_' and len(zh) > 6: break
        if c == 'person' and p != 'names_name_' and not capsyl(nfc(vi), len(zh)): break
        add(zh, vi, c)
        break

# full person names in running text: zh has surname+given (2-4 chars), en has their pinyin
# ("Sun Shangxiang" / "Sun Shang Xiang"), vi has a capitalised run reading as those chars
PY = collections.defaultdict(set)
for k, (en, zh, vi) in b.items():
    if k.startswith('names_name_') and en and zh and HAN.match(zh):
        w = en.split()
        if len(w) == len(zh) and all(re.match(r'^[A-Za-z]+$', x) for x in w):
            for c, x in zip(zh, w): PY[c].add(x.lower())
SURN = {zh for k, (en, zh, vi) in b.items() if k.startswith('names_name_') and zh and HAN.match(zh) and len(zh) <= 2}
def pyre(s):
    alts = [PY.get(c) for c in s]
    if not all(alts): return None
    return [sorted(a) for a in alts]
textn = collections.defaultdict(collections.Counter)
for k, (en, zh, vi) in b.items():
    if not en or not zh or k.startswith(('names_', 'land_units_onscreen_name_')): continue
    vi = nfc(vi); low = ' ' + re.sub(r'[^a-z]+', ' ', en.lower()) + ' '; seen = set()
    for i in range(len(zh)):
        for sl in (1, 2):
            sur = zh[i:i + sl]
            if sur not in SURN or len(sur) != sl: continue
            for gl in (1, 2):
                z = zh[i:i + sl + gl]
                if len(z) != sl + gl or z in seen or not HAN.match(z): continue
                p = pyre(z)
                if not p: continue
                ps = ' '.join('(?:' + '|'.join(a) + ')' for a in p[:sl])
                pg = '(?:' + ''.join('(?:' + '|'.join(a) + ')' for a in p[sl:]) + '|' + ' '.join('(?:' + '|'.join(a) + ')' for a in p[sl:]) + ')'
                if not re.search(' ' + ps + ' ' + pg + ' ', low): continue
                seen.add(z)
                for a, e in spans(z, vi): textn[z][vi[a:e]] += 1
for z, c in textn.items():
    if z not in forms:
        forms[z].update(c); cat[z] = 'person'

# historical characters (db character_generation_templates, tools/templates.py): family + forename rows
for key, (fa, fo) in json.load(open(f'{N}/templates.json')).items():
    A = b.get('names_name_%d' % fa) if fa else None; B = b.get('names_name_%d' % fo)
    if not B or not B[1] or (fa and (not A or not A[1])): continue
    z = (A[1] if A else '') + B[1]; v = ((nfc(A[2]) + ' ') if A else '') + nfc(B[2])
    if not HAN.match(z) or len(z) < 2: continue
    forms[z][v] += 1; cat[z] = 'person'

# every person/place name's spellings in NQ running text (any row whose zh contains it)
byfirst = collections.defaultdict(list)
for zh in sorted((z for z in forms if len(z) >= 2 and cat[z] in ('person', 'place')), key=len, reverse=True): byfirst[zh[0]].append(zh)
text = collections.defaultdict(collections.Counter)
for k, (en, zh, vi) in b.items():
    if not en or not zh or k.startswith('names_'): continue
    vi = nfc(vi); found = set()
    for i, ch in enumerate(zh):
        for z in byfirst.get(ch, ()):
            if zh.startswith(z, i): found.add(z)
    for z in found:
        for f in {vi[a:e] for a, e in spans(z, vi)}: text[z][f] += 1

# per-char majority reading over person names (tie-breaker)
CR = collections.defaultdict(collections.Counter)
for zh, c in forms.items():
    if cat[zh] != 'person': continue
    for f, n in c.items():
        if reads(zh, f):
            for ch, x in zip(zh, f.replace('-', ' ').split()): CR[ch][yi(x)] += n
def score(zh, f):
    sy = f.replace('-', ' ').split()
    return sum(1 for ch, x in zip(zh, sy) if CR[ch] and CR[ch].most_common(1)[0][0] == yi(x))

SUR = [('长孙', r'Tr[ưườ]+ng Tôn', 'Trưởng Tôn'), ('吕', r'L[ãữ]', 'Lã'), ('段', r'Đo[ạà]n', 'Đoàn'),
       ('任', r'Nhi[ệê]m|Nhân', 'Nhậm'), ('曾', r'T[ằ]ng', 'Tăng')]
KEEP_LA = {'吕不韦', '吕望', '吕尚'}
lead = json.load(open(f'{R}/names_lead.json')); nfix = json.load(open(f'{R}/names_fix.json'))
dec = {}
for p in ('307', '384'):
    for zh, to in lead.get(p, {}).items(): dec.setdefault(zh, (to, f'names_lead {p}'))
    for zh, d in nfix.get(p, {}).items(): dec.setdefault(zh, (d['to'], f'names_fix {p}'))

canon, meta = {}, {}
for zh, c in forms.items():
    nq, n = c.most_common(1)[0]
    vi, rule = nq, ''
    person = cat[zh] in ('person', 'place') and len(zh) <= 4
    if person and len(c) > 1:
        top = [f for f, k in c.items() if k == n]
        if len(top) > 1:
            best = max(top, key=lambda f: (reads(zh, f), score(zh, f), -list(c).index(f)))
            if best != nq: vi, rule = best, 'tie between NQ table forms; majority per-char reading'
    DESC = ('Núi ', 'Sông ', 'Kênh ', 'Đập ', 'Hồ ', 'Cảng ', 'Đèo ', 'Ải ', 'Vạn Lý ', 'Ruộng', 'Bãi ', 'Rừng ', 'Thác ', 'Đầm ')
    if person and not reads(zh, vi) and not vi.startswith(DESC) and len(vi.split()) == len(zh):
        alt = [f for f, _ in c.most_common() if reads(zh, f)] or [f for f, k in text[zh].most_common() if k >= 2 and reads(zh, f)]
        if alt: vi, rule = alt[0], 'NQ table form misreads the chars; other NQ form'
        elif len(zh) <= 3 and len(vi.split()) == len(zh):
            a2 = ' '.join((forms[ch].most_common(1)[0][0] if ch in forms and rd(ch, forms[ch].most_common(1)[0][0]) else x) for ch, x in zip(zh, vi.split()))
            if a2 != vi and reads(zh, a2): vi, rule = a2, 'NQ misreads the chars; rebuilt from NQ single-char name rows'
    if zh in dec and dec[zh][0] != vi: vi, rule = dec[zh][0], dec[zh][1]
    if cat[zh] in ('person', 'faction') and zh not in KEEP_LA:
        for s, pat, to in SUR:
            if zh.startswith(s) and (len(zh) > len(s) or cat[zh] == 'person'):
                v2 = re.sub('^(?:' + pat + r')(?=$| )', to, vi)
                if v2 != vi: vi, rule = v2, f'surname {s} = {to}'
                break
    if zh in MANUAL: vi, rule = MANUAL[zh], 'lead ruling'
    canon[zh] = vi
    meta[zh] = {'vi': vi, 'cat': cat[zh], 'nq': nq, 'forms': dict(c), 'text': dict(text.get(zh, {}))}
    if rule: meta[zh]['rule'] = rule

for zh, vi in MANUAL.items():
    if zh not in canon:
        canon[zh] = vi; meta[zh] = {'vi': vi, 'cat': 'person', 'nq': '', 'forms': {}, 'text': {}, 'rule': 'lead ruling'}
# ---- 2026-12-18 canon audit -------------------------------------------------------------------------------
# canon_fix.json {zh: {vi, why}}: wrong Hán Việt readings the rules above introduced (ties settled by row order,
# reads() passing chars hv_full.json lacks), checked by hand against Unihan, hv.json and the Tam Quốc tradition;
# then the i/y rule (build_canon_lib.iy) on every entry; then faction names = the reviewed final faction rows
# (nq_final.json after factnorm), when they exist. meta[zh]['prev'] keeps the form before these steps;
# canon_changes.json {zh: [prev, new]} (persons/places) feeds the running-text fix in merge.py and Butian's stale-spelling rewrite.
from build_canon_lib import iy
CF = {z: d for z, d in json.load(open(f'{N}/canon_fix.json')).items() if not z.startswith('_')} if os.path.exists(f'{N}/canon_fix.json') else {}
# geo check (2026-12-18): canon_fix place entries with "cat" are added when the name tables lack them (places named only
# in running text or in mod text); their "from" spellings join meta text forms (merge.py VAR, Butian stale aliases),
# and an entry whose canon form is already right still gets a canon_changes row [from[0], vi] so they are rewritten.
for z, d in CF.items():
    if z not in canon and d.get('cat'):
        fr = [nfc(f) for f in d.get('from', [])]
        canon[z] = fr[0] if fr else nfc(d['vi'])
        meta[z] = {'vi': canon[z], 'cat': d['cat'], 'nq': fr[0] if fr else '', 'forms': {}, 'text': {}}
    if z in meta and d.get('from'):
        for f in d['from']: meta[z]['text'].setdefault(nfc(f), 1)
FROWS = collections.defaultdict(collections.Counter)
if os.path.exists(f'{N}/nq_final.json'):
    _fin = json.load(open(f'{N}/nq_final.json'))
    for k, (en, zh, v0) in b.items():
        if zh and k.startswith(('factions_screen_name_', 'campaign_group_faction_cosmetic_overrides_name_')):
            FROWS[zh][nfc(_fin.get(k, v0))] += 1
nchg = collections.Counter()
for zh in sorted(canon):
    old = canon[zh]; v = old; rule = None
    if zh in CF: v, rule = nfc(CF[zh]['vi']), 'canon_fix: ' + CF[zh]['why']
    elif meta[zh]['cat'] == 'faction' and zh in FROWS and not HANX.search(FROWS[zh].most_common(1)[0][0]):
        f0 = FROWS[zh].most_common(1)[0][0]
        if f0 != v: v, rule = f0, 'faction name = reviewed final row'
    v2 = iy(v)
    if v2 != v: v, rule = v2, rule or 'i/y rule (NQ majority per syllable)'
    if v != old:
        canon[zh] = v; meta[zh]['vi'] = v; meta[zh]['rule'] = rule; meta[zh]['prev'] = old
        nchg[rule.split(':')[0] if rule.startswith('canon_fix') else rule] += 1
for zh in CF:
    if zh not in canon: print('canon_fix entry not in canon:', zh)
for zh, d in CF.items():
    if d.get('from') and 'prev' not in meta.get(zh, {'prev': 1}):
        meta[zh]['prev'] = nfc(d['from'][0]); meta[zh]['rule'] = meta[zh].get('rule') or 'canon_fix: ' + d['why']
json.dump({z: [m['prev'], m['vi']] for z, m in sorted(meta.items()) if 'prev' in m and m['cat'] in ('person', 'place')},
          open(f'{N}/canon_changes.json', 'w'), ensure_ascii=False, indent=0)
print('canon audit changes', dict(nchg))
json.dump(dict(sorted(canon.items())), open(f'{N}/canon_names.json', 'w'), ensure_ascii=False, indent=0)
json.dump(dict(sorted(meta.items())), open(f'{N}/canon_meta.json', 'w'), ensure_ascii=False, indent=0)

# name_clashes.tsv: NQ spellings (name tables or running text) that differ from the canon form
rows = []
for z, m in meta.items():
    var = collections.Counter()
    for f, k in m['forms'].items():
        if f != m['vi']: var[f] += k
    for f, k in m['text'].items():
        if f != m['vi'] and f.lower() not in m['vi'].lower(): var[f] += k
    for f, k in var.items():
        rule = m.get('rule', '') if f == m['nq'] or f in m['forms'] else 'NQ text variant; canon = name-table form'
        if f.lower() == m['vi'].lower(): rule = 'case only'
        rows.append((z, f, m['vi'], k, rule or 'minority NQ table form'))
rows.sort(key=lambda r: (-r[3], r[0]))
with open(f'{N}/name_clashes.tsv', 'w') as o:
    o.write('zh\tNQ form\tour form\trows\trule\n')
    for r in rows: o.write('\t'.join(map(str, r)) + '\n')
print('canon', len(canon), dict(collections.Counter(m['cat'] for m in meta.values())),
      'changed from NQ majority', sum(1 for m in meta.values() if m['vi'] != m['nq']), 'clash rows', len(rows))
