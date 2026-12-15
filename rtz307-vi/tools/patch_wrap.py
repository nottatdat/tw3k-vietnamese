"""Replace the CJK character-count wrap functions in an existing Vietnamese pack's Lua with the
space-aware vi_wrap.lua body. usage: python3 -I patch_wrap.py <in.pack> <out.pack>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
VI_WRAP = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vi_wrap.lua'), encoding='utf8').read()
HEADS = {'function kit.wrap(text, width)': '', 'local function wrap(text, width)': '',
         'local function wrap(s, limit)': '\tlocal text, width = s, limit;\n'}
def wrap_fix(d, path):
    n = 0
    for head, pro in HEADS.items():
        i = d.find('\n' + head + '\n')
        if i < 0: continue
        if 'codex' in path.lower() and head == 'local function wrap(text, width)': continue  # per-paragraph caller of kit.wrap
        j = d.index('\nend;\n', i)
        d = d[:i] + '\n' + head + '\n' + pro + VI_WRAP + d[j:]; n += 1
    return d, n
src, dst = sys.argv[1], sys.argv[2]
typ, ents = pack.read_pack(src); files = []; total = 0
for e in ents:
    data = pack.get(src, e)
    if e[0].endswith('.lua'):
        d, n = wrap_fix(data.decode('utf8'), e[0])
        if n: print('  patched', e[0], n); total += n; data = d.encode('utf8')
    files.append((e[0], data))
pack.write_pack(dst, files, typ)
print('wrote', dst, len(files), 'files,', total, 'wrap functions replaced')
