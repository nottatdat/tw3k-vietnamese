"""Plain-Vietnamese restyle applied by every build to OUR translations (not to NQ text).
Data: vi-review/restyle.json = {"drop": {hv: replacement}, "win": {old window: new window}}
- "win": exact phrase rewrites made by agents for context-dependent terms (applied first, longest first);
- "drop": drop-in term swaps, matched on syllable boundaries, case-insensitive, longest first; the replacement takes
  the case pattern of the matched text (Title, ALL CAPS, lower).
usage (library): from restyle import restyle; restyle(vi) -> vi
CLI: python3 -I tools/restyle.py "some text" """
import json, os, re, sys
_W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_D = None


def _load():
    global _D
    if _D is None:
        p = os.path.join(_W, 'restyle.json')
        d = json.load(open(p)) if os.path.exists(p) else {'drop': {}, 'win': {}}
        wins = sorted(d.get('win', {}).items(), key=lambda x: -len(x[0]))
        drops = sorted(d.get('drop', {}).items(), key=lambda x: -len(x[0]))
        if drops:
            alt = '|'.join(r'\s+'.join(map(re.escape, hv.split())) for hv, _ in drops)
            rx = re.compile(r'(?<![\w])(' + alt + r')(?![\w])', re.I)
        else:
            rx = None
        _D = (wins, {' '.join(hv.lower().split()): to for hv, to in drops}, rx)
    return _D


def _case(src, rep):
    if src.isupper() and len(src) > 1: return rep.upper()
    if src[:1].isupper(): return rep[:1].upper() + rep[1:]
    return rep


def restyle(s):
    if not s: return s
    wins, drops, rx = _load()
    for a, b in wins:
        if a in s: s = s.replace(a, b)
    if rx is not None:
        s = rx.sub(lambda m: _case(m.group(0), drops[' '.join(m.group(0).lower().split())]), s)
    return s


if __name__ == '__main__':
    print(restyle(' '.join(sys.argv[1:])))
