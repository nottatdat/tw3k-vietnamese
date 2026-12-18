"""Shared effect-wording layer: one Vietnamese form per effect label in every pack we build.

Reads effect_forms.json (next to this file):
  rules:  phrase rules, gated by the SOURCE text (zh regex for the Chinese mods, en regex for vanilla/190e)
          {"id", "zh": regex, "en": regex, "sub": [[vi regex, replacement], ...], "scope": "label"|"effect"|"inline",
           "why": "..."}
          scope "label"  = effect rows that are short stat lines only
                "effect" = every effects_description_* row (default)
                "inline" = also effect lines inside other texts (fix_text), e.g. Butian payload texts
                "all"    = every row of the pack (term renames, vanilla only through vi-fonts/build.py)
  labels: exact labels {"zh:<label>" | "en:<label>": canonical vi label}; the label part of an effect row
          (after an order-title prefix "X·", without markup and number placeholders) is replaced as a whole.
Usage in a build:
  sys.path.insert(0, '<playground>/vi-review/effects'); import efx
  rows_out = efx.fix_rows(rows_out, rows_src, lang='zh')     # same order, (key, text, tooltip_flag)
  vi = efx.fix(key, vi, zh=..., en=...)                         # single row
  vi = efx.fix_text(vi, zh)                                    # effect lines inside other texts (inline rules)
"""
import os, re, json, unicodedata, sys
_H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_H, 'tools'))
from norm import label as _label, vlabel as _vlabel, split_title, is_label  # noqa: E402
PFX = 'effects_description_'
_D = json.load(open(os.path.join(_H, 'effect_forms.json'), encoding='utf-8'))
_RULES = []
for r in _D['rules']:
    _RULES.append(dict(r, _zh=re.compile(r['zh']) if r.get('zh') else None, _en=re.compile(r['en'], re.I) if r.get('en') else None,
                       _sub=[(re.compile(a), b) for a, b in r['sub']]))
_A = os.path.join(_H, 'effect_labels_auto.json')
AUTO = json.load(open(_A, encoding='utf-8')) if os.path.exists(_A) else {}
LABELS = dict(AUTO); LABELS.update(_D.get('labels', {}))      # hand labels win over the derived ones
STATS = {}
_NUMTOK = re.compile(r'(?:\[\[b\]\])+\s*[+-]?%[+-]?[nd]%?\s*(?:\[\[/b\]\])+|[+-]?%[+-]?[nd]%?')


def _case(m_text, rep):
    if m_text[:1].isupper() and rep[:1].islower(): return rep[:1].upper() + rep[1:]
    return rep


def _apply_rule(r, vi):
    for rx, rep in r['_sub']:
        def f(m, rep=rep):
            return _case(m.group(0), m.expand(rep))
        vi2 = rx.sub(f, vi)
        if vi2 != vi:
            STATS[r['id']] = STATS.get(r['id'], 0) + 1; vi = vi2
    return vi


def _gate(r, zh, en):
    if zh and r['_zh'] is not None and r['_zh'].search(zh): return True
    if en and r['_en'] is not None and r['_en'].search(en): return True
    return False


def _relabel(vi, old, new):
    """replace the label words `old` (normalised) in the label part of vi by `new`, keep markup / numbers"""
    pre, rest = split_title(vi)
    # contiguous occurrence (case-insensitive) in the visible text
    i = rest.casefold().find(old.casefold())
    if i >= 0:
        seg = rest[i:i + len(old)]
        start = not re.sub(r'\[\[[^\]]*\]\]', '', rest[:i]).strip()   # label opens the row (only markup before it)
        rep = new[:1].upper() + new[1:] if (start or seg[:1].isupper()) else new
        return pre + rest[:i] + rep + rest[i + len(old):]
    # label split by the number ("Sản lượng [[b]]%+n%[[/b]] (từ nông nghiệp)"): rebuild "<label> <number>"
    m = _NUMTOK.search(rest)
    if m and _vlabel(rest) == old and not re.search(r'\[\[(?!/?b\]\])', rest):
        head = rest[:m.start()]; num = m.group(0); tail = rest[m.end():]
        if _vlabel(head) and _vlabel(tail):
            return pre + new[:1].upper() + new[1:] + ' ' + num.strip()
    return None


def fix(key, vi, zh=None, en=None, all_rows=False):
    """one row -> fixed vi. zh / en = source text of the same row (whichever the pack translates from)."""
    if not vi: return vi
    eff = key.startswith(PFX)
    if not eff and not all_rows: return vi
    vi0 = vi = unicodedata.normalize('NFC', vi)
    src = zh or en or ''
    lab = eff and is_label(src) if src else False
    for r in _RULES:
        sc = r.get('scope', 'effect')
        if sc == 'all':
            if not all_rows: continue
        elif not eff: continue
        if sc == 'label' and not lab: continue
        if _gate(r, zh, en): vi = _apply_rule(r, vi)
    if eff:
        k = None
        if zh: k = 'zh:' + _label(split_title(zh)[1])
        if en and (k is None or k not in LABELS): k = 'en:' + _label(split_title(en)[1])
        new = LABELS.get(k) if k else None
        if new:
            old = _vlabel(split_title(vi)[1])
            if old.casefold() != new.casefold():
                v2 = _relabel(vi, old, new)
                if v2 is not None: vi = v2; STATS['label'] = STATS.get('label', 0) + 1
                else: STATS.setdefault('_relabel_failed', []).append(key)
        if lab:
            vi = re.sub(r'\b([Tt])ỷ lệ\b', r'\1ỉ lệ', vi)
            vi = re.sub(r'(?:(?<=[^\W\d_])|(?<=\)))(\[\[b\]\][+-]?%)', r' \1', vi)     # "Sĩ khí[[b]]%+n" -> "Sĩ khí [[b]]%+n"
    if vi != vi0: STATS['rows'] = STATS.get('rows', 0) + 1
    return vi


AMOUNT = re.compile(r'[+＋\-－]\s*\d')


def fix_text(vi, zh, need_amount=True):
    """effect lines inside other texts (faction traits, payloads, Lua tooltips): inline rules only, gated by the Chinese
    source; by default only for sources that carry an amount (+5, -10%), i.e. texts that list effects."""
    if not vi or not zh or (need_amount and not AMOUNT.search(zh)): return vi
    for r in _RULES:
        if (r.get('inline') or r.get('scope') == 'inline') and _gate(r, zh, None): vi = _apply_rule(r, vi)
    return vi


def fix_rows(out_rows, src_rows, lang='zh'):
    """builds: out_rows [(key, vi, tt)] and src_rows [(key, source, tt)] of the same loc file, same order"""
    src = {k: t for k, t, *_ in src_rows}
    res = []
    for k, v, *rest in out_rows:
        if k.startswith(PFX):
            s = src.get(k)
            v = fix(k, v, zh=s if lang == 'zh' else None, en=s if lang == 'en' else None)
        res.append((k, v, *rest))
    return res
