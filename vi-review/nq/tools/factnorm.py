"""Normalise rebel/separatist faction names (factions_* rows) to one pattern (TERMS.md):
  X Separatists            -> Quân ly khai X
  X Renegades              -> Loạn quân X
  X Separatist Renegades   -> Loạn quân ly khai X
  X Commandery ...         -> ... cường hào X      X Tribes ... -> ... bộ lạc X
  Lady of X ...            -> ... X vương phu nhân  Prince of X -> X vương   Duke of X -> X công
Reads worker outputs out/c*.json (after validation) and writes the normalised forms into fixes.json
(only where they differ). The stem X is taken from the worker text with known prefixes stripped.
usage: python3 -I tools/factnorm.py"""
import json, os, re, glob
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
units = {u['id']: u for u in json.load(open(f'{N}/units.json'))}
fx = json.load(open(f'{N}/fixes.json')) if os.path.exists(f'{N}/fixes.json') else {}
EN = re.compile(r"^(Prince of |Duke of |Lady of )?(.+?)( Commandery)?( Tribes)?( Separatists?)?( Renegades)?$")
PRE = re.compile(r'^(loạn quân|phiến quân|phản quân|quân phản loạn|quân ly khai|phe ly khai|ly khai|cường hào|bộ lạc|nữ chúa)\s+', re.I)
SUF = {'Lady of ': re.compile(r'\s+(vương phu nhân|vương)$'), 'Prince of ': re.compile(r'\s+vương$'), 'Duke of ': re.compile(r'\s+công$')}
n = 0
acc = {}
for f in sorted(glob.glob(f'{N}/accepted/c*.json')): acc.update(json.load(open(f)))
for uid, u in units.items():
        v = acc.get(uid, u['vi'])
        if not all(k.startswith('factions_screen_') for k in u['keys']): continue
        m = EN.match(u['en'].strip())
        if not m: continue
        title, _, cmd, tri, sep, ren = m.groups()
        if not (title or cmd or tri or sep or ren): continue
        s = fx.get(uid, v).strip()
        while True:
            s2 = PRE.sub('', s)
            if title: s2 = SUF[title].sub('', s2)
            if s2 == s: break
            s = s2
        if not s or not s[:1].isupper(): continue   # stem must start with a proper name
        if title == 'Lady of ': s += ' vương phu nhân'
        elif title == 'Prince of ': s += ' vương'
        elif title == 'Duke of ': s += ' công'
        if tri: s = 'bộ lạc ' + s
        if cmd: s = 'cường hào ' + s
        if ren: s = 'Loạn quân ' + ('ly khai ' if sep else '') + s
        elif sep: s = 'Quân ly khai ' + s
        else: s = s[:1].upper() + s[1:]
        if s != v and fx.get(uid) != s: fx[uid] = s; n += 1
json.dump(fx, open(f'{N}/fixes.json', 'w'), ensure_ascii=False, indent=1)
print('faction names normalised', n, 'fixes total', len(fx))
