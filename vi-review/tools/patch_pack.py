"""Rewrite Vietnamese strings inside a finished pack (for packs whose build tooling is gone, e.g. Ming 1644).
map.json = {"old vi string": "new vi string", ...}; also optional "__sub__": [[regex, repl], ...] applied to every
loc text and every Lua string literal after the exact-match pass.
Loc rows: text equal to an old string is replaced. Lua: every "..." / '...' literal whose decoded value equals an
old string is re-encoded with the new value (comments untouched). Optional "__key__": {loc key: text} sets loc rows by key. Other files are copied byte for byte.
usage: python3 -I tools/patch_pack.py <in.pack> <out.pack> <map.json>"""
import sys, os, re, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'hx25-vi', 'tools'))
import pack
src, dst, mp = sys.argv[1:4]
m = json.load(open(mp))
subs = [(re.compile(a), b) for a, b in m.pop('__sub__', [])]
keys = m.pop('__key__', {})  # loc-only overrides by row key (e.g. the date format)
LIT = re.compile(r'--\[(=*)\[.*?\]\1\]|--[^\n]*|"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'', re.S)
ESC = {'n': '\n', 't': '\t', '\\': '\\', '"': '"', "'": "'", 'r': '\r'}
def dec(s): return re.sub(r'\\(.)', lambda x: ESC.get(x.group(1), '\\' + x.group(1)), s)
def enc(s, q): return s.replace('\\', '\\\\').replace(q, '\\' + q).replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
def fix(t):
    t2 = m.get(t, t)
    for r, b in subs: t2 = r.sub(b, t2)
    return t2
n = {'loc': 0, 'lua': 0}
def lua(code):
    def rep(x):
        if x.group(0).startswith('--'): return x.group(0)
        q = '"' if x.group(2) is not None else "'"
        raw = x.group(2) if q == '"' else x.group(3)
        v = dec(raw); v2 = fix(v)
        if v2 == v: return x.group(0)
        n['lua'] += 1; return q + enc(v2, q) + q
    return LIT.sub(rep, code)
typ, ents = pack.read_pack(src); files = []
for e in ents:
    d = pack.get(src, e); low = e[0].lower()
    if low.endswith('.loc'):
        rows = []
        for k, t, tt in pack.read_loc(d):
            t2 = keys[k] if k in keys else fix(t)
            if t2 != t: n['loc'] += 1
            rows.append((k, t2, tt))
        d = pack.write_loc(rows)
    elif low.endswith('.lua'):
        d = lua(d.decode('utf8')).encode('utf8')
    files.append((e[0], d))
pack.write_pack(dst, files, typ & 0xF)
print('patched', n, '->', dst)
