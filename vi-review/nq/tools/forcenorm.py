"""One pattern for the 1464 'You are attacking/defending against X (military) force!' rows
(factions_attack_desc_* / factions_defend_desc_*), using the final faction name of the same faction
(factions_screen_name_<same suffix>) when its English matches X:
  attack: Đang tấn công đạo quân của <name>!     defend: Đang phòng ngự trước đạo quân của <name>!
  <name> starting with 'Quân ' / 'Loạn quân ' -> 'đạo quân ly khai X' / 'đạo loạn quân X' (no 'quân của Quân').
Rows whose English X does not match the faction's screen name are left as the worker wrote them.
Run AFTER merge.py (reads nq_final.json), then run merge.py again. Writes fixes.json (unit ids).
usage: python3 -I tools/forcenorm.py"""
import json, os, re
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = json.load(open(f'{N}/base.json'))
final = json.load(open(f'{N}/nq_final.json'))
units = json.load(open(f'{N}/units.json'))
fx = json.load(open(f'{N}/fixes.json'))
EN = re.compile(r"^You are (attacking|defending against) (?:an? |the )?(.+?) (?:military )?force!?$")
VI = re.compile(r'^Đang (?:tấn công|chống đỡ|phòng ngự)(?: chống lại| trước)? (?:một )?(?:đạo )?(?:quân )?(?:của )?(.+?)!$')
REBEL = {'Rebel': 'phản loạn', 'Rebels': 'phản loạn', 'Yellow Turban Rebels': 'phản loạn Khăn Vàng'}
def vi(k): return final.get(k, base[k][2])
n = skip = 0
LEFT = []
for u in units:
    ks = u['keys']
    if not all(k.startswith(('factions_attack_desc_', 'factions_defend_desc_')) for k in ks): continue
    m = EN.match(u['en'].strip())
    if not m: skip += 1; LEFT.append((u['en'], '')); continue
    mode, x = m.groups()
    names = set()
    for k in ks:
        suf = re.sub(r'^factions_(attack|defend)_desc_', '', k)
        sk = 'factions_screen_name_' + suf
        if sk not in base: continue
        sen = base[sk][0].strip()
        if sen.rstrip('s') != x.rstrip('s'): continue
        names.add(vi(sk).strip())
    if len(names) == 1: nm = names.pop()
    else:   # fallback: take the name from the current text, recast to the pattern
        cur = vi(ks[0]).strip()
        mm = VI.match(cur)
        if not mm: skip += 1; LEFT.append((x, cur)); continue
        nm = mm.group(1).strip()
        if x in REBEL: nm = REBEL[x]
        elif 'Separatist' not in x and nm.startswith('ly khai '): nm = nm[8:]   # English has no 'Separatists': follow it
        if re.search(r'Separatists?n?$', x):
            nm = re.sub(r'^(?:[Pp]hản quân|[Pp]hiến quân|[Qq]uân ly khai|[Ll]y khai)\s+', '', nm)
            nm = re.sub(r'^(?:[Cc]ường hào)\s+(.*)$', r'\1', nm) if 'Commandery' not in x else nm
            nm = 'Quân ly khai ' + nm
        if not nm[:1].isupper() and not re.match(r'(cường hào|phản quân|phản loạn|bộ lạc|bọn|nhà|đế quốc|người chơi|đồng minh|địch)', nm): skip += 1; LEFT.append((x, nm)); continue
        if 'Player' in x or 'Allied' in x or 'Enemy' in x or nm.startswith('phản loạn'): pass
        elif not nm[:1].isupper(): nm = nm[:1].upper() + nm[1:]
    if nm.startswith('phản loạn'): obj = 'đạo quân ' + nm
    elif nm.startswith('Quân '): obj = 'đạo quân ' + nm[5:]
    elif nm.startswith('Loạn quân '): obj = 'đạo loạn quân ' + nm[10:]
    else:
        if re.match(r'(Nhà|Cường hào|Phản quân|Bộ lạc|Bọn|Đế quốc|Thổ phỉ|Hải tặc|Giặc)\b', nm): nm = nm[:1].lower() + nm[1:]
        obj = 'đạo quân của ' + nm
    s = ('Đang tấn công ' if mode == 'attacking' else 'Đang phòng ngự trước ') + obj + '!'
    s = re.sub(r'(\w) Vương( phu nhân)?!$', r'\1 vương\2!', s)
    s = s.replace('đạo quân của phản quân', 'đạo quân phản loạn').replace('đạo quân nổi dậy', 'đạo quân phản loạn')
    if fx.get(u['id']) != s: fx[u['id']] = s; n += 1
json.dump(fx, open(f'{N}/fixes.json', 'w'), ensure_ascii=False, indent=1)
for l in LEFT: print('  left:', *l)
print('force rows normalised', n, 'left as is', skip, 'fixes total', len(fx))
