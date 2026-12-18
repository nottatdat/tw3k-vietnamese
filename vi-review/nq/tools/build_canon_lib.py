"""shared helpers: Hán Việt reading checks and name-span finder"""
import json, re, os
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.dirname(N)
HV = {c: set(v) for c, v in json.load(open(f'{R}/hv_full.json')).items()}
HV2 = {c: set(v) for c, v in json.load(open(f'{R}/hv.json')).items()}
UPW = re.compile(r"[^\W\d_]+")

def yi(s):  # old/new spelling: Lí/Lý, Kì/Kỳ ... count as the same syllable
    s = s.lower()
    s = s.replace('ý', 'í').replace('ỳ', 'ì').replace('ỷ', 'ỉ').replace('ỹ', 'ĩ').replace('ỵ', 'ị')
    if s.endswith('y') and not s.endswith(('ay', 'ây', 'uy', 'oy')): s = s[:-1] + 'i'
    return s

EXTRA = {'燮': {'nhiếp'}, '郁': {'uất'}, '慧': {'huệ'}, '静': {'tịnh'}, '会': {'cối'}, '邳': {'bì'}, '浦': {'phố', 'phổ'}, '并': {'tịnh'}}
BAD = {'玉': {'túc', 'du', 'vũ'}, '子': {'tí'}, '丽': {'li'}}
def rd(c, syl):
    r = HV.get(c)
    if not r: return True
    s = yi(syl)
    if s in BAD.get(c, ()): return False
    return any(yi(x) == s for x in r | HV2.get(c, set()) | EXTRA.get(c, set()))
def reads(zh, f):
    sy = f.replace('-', ' ').split()
    return len(sy) == len(zh) and all(rd(c, x) for c, x in zip(zh, sy))

def spans(zh, vi):
    """capitalised syllable runs in vi that read as zh"""
    toks = list(UPW.finditer(vi)); n = len(zh); out = []
    for i in range(len(toks) - n + 1):
        seg = toks[i:i + n]
        if not all(t.group(0)[:1].isupper() for t in seg): continue
        if any(vi[seg[j].end():seg[j + 1].start()] not in (' ', '-') for j in range(n - 1)): continue
        if all(c in HV and rd(c, t.group(0)) for c, t in zip(zh, seg)): out.append((seg[0].start(), seg[-1].end()))
    return out


# i/y in name syllables (2026-12-18 canon audit): one spelling per syllable = NQ's majority in capitalised words
# (counted over all NQ rows: Lý 205/Lí 28, Kỳ 133/Kì 17, Ký 122/Kí 9, Hy 95/Hi 43, Ly 49/Li 34, Mỹ 21/Mĩ 9, Tỷ 35/Tỉ 19 ...;
#  but Mi 39/My 2 (Mi Trúc, Nga Mi), Ti 35/Ty 2 (Tiên Ti), Tí 14/Tý 1, Tị 5/Tỵ 0, Mị 10/Mỵ 0, Ki 8/Ky 0, Hĩ 19/Hỹ 0,
#  Vi/Vĩ/Sĩ always i). Applies to capitalised syllables only.
IY = {'hi': 'hy', 'hí': 'hý', 'hỉ': 'hỷ', 'kí': 'ký', 'kì': 'kỳ', 'kỉ': 'kỷ', 'kĩ': 'kỹ', 'kị': 'kỵ', 'li': 'ly', 'lí': 'lý',
      'lì': 'lỳ', 'mĩ': 'mỹ', 'tỉ': 'tỷ', 'tì': 'tỳ',
      'hỹ': 'hĩ', 'ky': 'ki', 'my': 'mi', 'mỳ': 'mì', 'mỷ': 'mỉ', 'mỵ': 'mị', 'ty': 'ti', 'tý': 'tí', 'tỵ': 'tị',
      'vy': 'vi', 'vý': 'ví', 'vỹ': 'vĩ', 'vỵ': 'vị', 'sy': 'si', 'sý': 'sí', 'sỷ': 'sỉ', 'sỹ': 'sĩ'}
_IYW = re.compile(r"(?<![^\W\d_])([HKLMTVS])([iíìỉĩịyýỳỷỹỵ])(?![^\W\d_])|(?<![^\W\d_])([HKLMTVS])([IÍÌỈĨỊYÝỲỶỸỴ])(?![^\W\d_])")
def iy(v):
    def r(m):
        if m.group(1):
            t = IY.get((m.group(1) + m.group(2)).lower())
            return t[0].upper() + t[1:] if t else m.group(0)
        t = IY.get((m.group(3) + m.group(4)).lower())
        return t.upper() if t else m.group(0)
    return _IYW.sub(r, v)
