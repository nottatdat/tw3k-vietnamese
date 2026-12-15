import re,glob,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import pack
HAN=re.compile('[㐀-鿿]'); STR=re.compile(r'"((?:\\.|[^"\\\n])*)"')
def lua_strings(txt):
    """yield (match, inner) for double-quoted literals with Han chars, outside -- comments"""
    for m in STR.finditer(txt):
        ls=txt.rfind('\n',0,m.start())+1; pre=txt[ls:m.start()]
        if '--' in pre and not pre.count('"')%2: continue
        if HAN.search(m.group(1)): yield m, m.group(1)
def loc_rows(path): return pack.read_loc(open(path,'rb').read())

class Lit:
    """a Lua string literal: start/end offsets of the whole token, inner text (raw, escapes kept), quote ' \" or [=*["""
    __slots__ = ('a', 'b', 'inner', 'q')
    def __init__(s, a, b, inner, q): s.a, s.b, s.inner, s.q = a, b, inner, q
    def start(s): return s.a
    def end(s): return s.b
    def group(s, i=0): return s.inner if i == 1 else None
LONG = re.compile(r'\[(=*)\[')
def lua_literals(txt):
    """yield every string literal outside comments (both quote styles and long brackets)"""
    i, n = 0, len(txt)
    while i < n:
        c = txt[i]
        if c == '-' and txt.startswith('--', i):
            m = LONG.match(txt, i + 2)
            if m:
                e = txt.find(']' + m.group(1) + ']', m.end()); i = n if e < 0 else e + len(m.group(1)) + 2
            else:
                e = txt.find('\n', i); i = n if e < 0 else e
            continue
        if c in '"\'':
            j = i + 1
            while j < n and txt[j] != c and txt[j] != '\n':
                j += 2 if txt[j] == '\\' else 1
            yield Lit(i, j + 1, txt[i + 1:j], c); i = j + 1; continue
        if c == '[':
            m = LONG.match(txt, i)
            if m:
                close = ']' + m.group(1) + ']'; e = txt.find(close, m.end())
                if e < 0: e = n
                yield Lit(i, e + len(close), txt[m.end():e], m.group(0)); i = e + len(close); continue
        i += 1
def lua_strings_all(txt):
    """like lua_strings, but every quote style; yields (Lit, inner) for literals with Han"""
    for L in lua_literals(txt):
        if HAN.search(L.inner): yield L, L.inner
def lua_requote(L, v):
    """write translation v back in the literal's own quote style"""
    if L.q == '"': return '"' + v.replace('\\"', '"').replace('"', '\\"') + '"'
    if L.q == "'": return "'" + v.replace("\\'", "'").replace("'", "\\'") + "'"
    close = ']' + L.q[1:-1] + ']'
    assert close not in v, 'long string close inside translation'
    return L.q + v + close
