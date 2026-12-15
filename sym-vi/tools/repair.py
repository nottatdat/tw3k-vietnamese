"""Collect lines the build would reject (after its auto-fixes) into chunks/rNNN.json for a re-translation pass.
Each entry: {id, ctx, zh, prev, problem}. Lines whitelisted in fixes.json are skipped."""
import json, glob, re, collections, os, unicodedata
u = json.load(open('uniq.json'))
ctx = {}
for f in glob.glob('chunks/[cn]*.json'):
    for e in json.load(open(f)): ctx[e['id']] = e
tr = {}
for f in sorted(glob.glob('out/n*.json')) + sorted(glob.glob('out/c*.json')) + sorted(glob.glob('out/r*.json')):
    for k, v in json.load(open(f)).items(): tr[int(k)] = v
fixed = set(json.load(open('fixes.json'))) if os.path.exists('fixes.json') else set()
H = re.compile('[㐀-鿿]'); TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]'); NUM = re.compile(r'\d+')
out = []
for i, v in tr.items():
    s = u[i]
    if s in fixed or re.match(r'https?://', s): continue
    v = unicodedata.normalize('NFC', v)
    if '\n' in s and '\\n' not in s: v = v.replace('\\n', '\n')
    if '[[col' not in s: v = v.replace('[[col:red]][Trọng giáp][[/col]]', 'trọng giáp')
    p = None
    if sorted(TAG.findall(s)) != sorted(TAG.findall(v)): p = 'markup/placeholders differ: source has %s, yours has %s' % (TAG.findall(s), TAG.findall(v))
    elif H.search(v): p = 'Chinese characters left in the translation'
    else:
        m = collections.Counter(NUM.findall(s)) - collections.Counter(NUM.findall(v))
        if m: p = 'numbers missing from the translation: %s (a clause or note was probably dropped; translate everything)' % sorted(m)
    if p:
        e = {'id': i, 'ctx': ctx.get(i, {}).get('ctx', ''), 'zh': s, 'prev': tr[i], 'problem': p}
        if 'tm' in ctx.get(i, {}): e['tm'] = ctx[i]['tm']
        out.append(e)
for f in glob.glob('chunks/r*.json'): os.remove(f)
for n in range(0, len(out), 120):
    json.dump(out[n:n + 120], open('chunks/r%03d.json' % (n // 120), 'w'), ensure_ascii=False, indent=1)
print(len(out), 'lines to repair in', (len(out) + 119) // 120, 'chunks', collections.Counter(e['problem'].split(':')[0] for e in out))
