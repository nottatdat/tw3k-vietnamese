"""Rewrite split turn ordinals in the mod Lua before extraction (idempotent; originals kept in orig/):
   A..'第 ' .. EXPR .. ' 回合B'  ->  A .. 'lượt ' .. EXPR .. ' B'   (第N回合 = "turn N" = Vietnamese "lượt N")"""
import sys, os, glob, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import lua_literals
TIGHT = '，。；：）、！？」'
def q(L, s): return L.q + s + (L.q if L.q in '"\'' else ']' + L.q[1:-1] + ']')
total = 0
for f in sorted(glob.glob('src/*/script/**/*.lua', recursive=True)):
    o = 'orig/' + f
    if not os.path.exists(o): os.makedirs(os.path.dirname(o), exist_ok=True); shutil.copy2(f, o)
    d = open(o, encoding='utf8').read(); n = 0
    while True:
        lits = list(lua_literals(d)); hit = None
        for a, b in zip(lits, lits[1:]):
            mid = d[a.end():b.start()]
            m = re.fullmatch(r'(\s*\.\.\s*)([^"\'\n]+?)(\s*\.\.\s*)', mid)
            if m and a.q in '"\'' and b.q in '"\'' and re.search(r'第\s*$', a.inner) and re.match(r'\s*回合', b.inner):
                hit = (a, b, m); break
        if not hit: break
        a, b, m = hit
        ra = re.sub(r'第\s*$', '', a.inner); rb = re.sub(r'^\s*回合', '', b.inner)
        if rb and rb[0] not in TIGHT and not rb[0].isspace(): rb = ' ' + rb
        left = (q(a, ra) + ' .. ' if ra else '') + q(a, 'lượt ') + ' .. ' + m.group(2)
        right = (' .. ' + q(b, rb)) if rb else ''
        d = d[:a.start()] + left + right + d[b.end():]; n += 1
    if n: total += n; print(f'{n:3d} {f}')
    open(f, 'w', encoding='utf8').write(d)
print('ordinals rewritten:', total)
