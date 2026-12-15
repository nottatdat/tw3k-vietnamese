"""Collect Chinese strings from src/main (loc rows, Lua double-quoted literals, twui text attrs).
writes uniq.json (list), where.json {string: [campaigns]}, and reports Han left outside what we can translate."""
import sys, os, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HAN, lua_strings_all as lua_strings, lua_literals, loc_rows
from extract import skip_lua
XT = re.compile(r'\btext="([^"]*)"')
order, where, skipped, uncovered = [], {}, set(), []
# ids must stay stable once chunks are out: start from the previous list and only append
prev = json.load(open('uniq.json')) if os.path.exists('uniq.json') else []
def add(s, camp):
    if s not in where: where[s] = []; order.append(s)
    if camp not in where[s]: where[s].append(camp)
for camp in ('main',):
    for f in sorted(glob.glob(f'src/{camp}/text/**/*.loc', recursive=True)):
        for k, t, tt in loc_rows(f):
            if HAN.search(t): add(t, camp)
    for f in sorted(glob.glob(f'src/{camp}/script/**/*.lua', recursive=True)):
        d = open(f, encoding='utf8').read(); spans = []
        for m, s in lua_strings(d):
            spans.append((m.start(), m.end()))
            if skip_lua(s): skipped.add(s); continue
            if '|' in s:   # composite keys / "title||bio" records: translated part by part (build.py joins them)
                for part in s.split('|'):
                    if HAN.search(part): add(part, camp)
                continue
            add(s, camp)
        # Han left in code after removing every literal and comment
        mask = list(d)
        for L in lua_literals(d):
            for i in range(L.start(), L.end()): mask[i] = ' '
        import re as _re
        code = _re.sub(r'--\[(=*)\[.*?\]\1\]', ' ', ''.join(mask), flags=_re.S)
        for ln, line in enumerate(code.split('\n'), 1):
            line = line.split('--', 1)[0]
            if HAN.search(line): uncovered.append(f'{f}:{ln}: {line.strip()[:100]}')
    for f in sorted(glob.glob(f'src/{camp}/ui/**/*.xml', recursive=True)):
        for s in XT.findall(open(f, encoding='utf8').read()):
            if HAN.search(s): add(s, camp)
live = set(order)
order = prev + [x for x in order if x not in set(prev)]
for x in prev:
    where.setdefault(x, [])
print('appended', len(order) - len(prev), 'new; unused old', sum(1 for x in prev if x not in live))
json.dump(order, open('uniq.json', 'w'), ensure_ascii=False)
json.dump(where, open('where.json', 'w'), ensure_ascii=False)
both = sum(len(v) == 2 for v in where.values())
print(len(order), 'unique strings,', sum(map(len, order)), 'chars; in both campaigns:', both,
      '| lua pattern strings kept zh:', len(skipped), '| uncovered Han lines:', len(uncovered))
for x in sorted(skipped)[:20]: print('  skip', x[:100])
for x in uncovered[:30]: print('  UNCOVERED', x)
