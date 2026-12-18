"""Finalize-style pass for SYM's own translations (agent output), mirroring vi-review/tools/finalize.py:
terms.json drop-ins (single-form R/M terms; the term's zh must be in the source; title-case multiword matches = names,
capitalised rank titles and NOT_IN exceptions are left alone), hx25 lead renames (renames.json), dedup of repeats the
replacements create. Every change is validated (same tokens, no new Han); a failed change keeps the old text.
residue(pairs) counts old forms of every decided term still present where its zh is in the source."""
import json, re, os, collections
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VR = os.path.join(W, '..', 'vi-review')
terms = json.load(open(os.path.join(VR, 'terms.json')))
RENAMES = json.load(open(os.path.join(VR, 'renames.json')))['hx25'] + [['京营', 'Kinh doanh', 'Kinh quân']]
HAN = re.compile('[㐀-鿿\U00020000-\U0003FFFF]')
TOK = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|%[+-]?[a-zA-Z0-9%]|\\n|\n|[0-9]+')
DUP = re.compile(r'(?<![\w])((?:[\w]+ ){0,2}[\w]+) \1(?![\w])', re.I)
NOT_IN = {'giáo sĩ': ['传教士', '教士会', '天主', '耶稣'], 'tiên nhân': ['仙人'], 'các thần': ['诸臣'], 'bộ quân': ['全部'], 'công tự': ['公序良俗']}
RANKS = {'bộ soái', 'cừ soái', 'hào soái', 'di soái'}
norm = lambda h: ' '.join(h.lower().split())
drops = {hv: d['to'] for hv, d in terms.items() if '/' not in d['to'] and not d.get('win')}
dl = {norm(h): t for h, t in drops.items()}
dz = {norm(h): terms[h].get('zh') or [] for h in drops}
rx = re.compile(r'(?<![\w])(' + '|'.join(r'\s+'.join(map(re.escape, hv.split())) for hv in sorted(drops, key=len, reverse=True)) + r')(?![\w])', re.I)
ALL = {norm(h): (h, d) for h, d in terms.items()}
allrx = re.compile(r'(?<![\w])(' + '|'.join(r'\s+'.join(map(re.escape, hv.split())) for hv in sorted(terms, key=len, reverse=True)) + r')(?![\w])', re.I)


def case(src, rep):
    if src.isupper() and len(src) > 1: return rep.upper()
    if ' ' in src.strip() and all(w[:1].isupper() for w in src.split()): return ' '.join(w[:1].upper() + w[1:] for w in rep.split(' '))
    if src[:1].isupper(): return rep[:1].upper() + rep[1:]
    return rep


def _zh_ok(hv, src):
    k = norm(hv)
    if any(x in src for x in NOT_IN.get(k, ())): return False
    zs = dz.get(k)
    return not zs or any(z in src for z in zs)


def _keep(m):  # names (every syllable capitalised, multiword) and capitalised rank titles stay
    g = m.group(0)
    return (' ' in g and all(w[:1].isupper() for w in g.split())) or (g[:1].isupper() and norm(g) in RANKS)


def valid(old, new):
    return collections.Counter(TOK.findall(old)) == collections.Counter(TOK.findall(new)) and \
        (bool(HAN.search(new)) <= bool(HAN.search(old))) and new.strip() != ''


def fin(src, v0):
    v = rx.sub(lambda m: m.group(0) if _keep(m) or not _zh_ok(m.group(0), src) else case(m.group(0), dl[norm(m.group(0))]), v0)
    for key, old, to, *_tag in RENAMES:   # key 're:<regex>' = regex on the source (vi-review renames.json)
        if (re.search(key[3:], src, re.S) if key.startswith('re:') else key.lower() in src.lower()):
            v = re.sub(r'(?<![\w])(' + old + r')(?![\w])', lambda m: case(m.group(0), to), v, flags=re.I)
    v = DUP.sub(lambda m: m.group(1) if m.group(0).lower() not in v0.lower() else m.group(0), v)
    return v if v != v0 and valid(v0, v) else v0


def residue(pairs):
    """pairs: iterable of (src, vi). -> Counter {old form: count} where the term's zh is in src (names/ranks excluded)"""
    c = collections.Counter()
    for src, v in pairs:
        for m in allrx.finditer(v):
            if _keep(m): continue
            hv, d = ALL[norm(m.group(0))]
            if any(z in src for z in d.get('zh', [])) and not any(x in src for x in NOT_IN.get(norm(hv), ())): c[hv] += 1
    return c
