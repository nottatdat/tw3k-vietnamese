"""Make translation chunks for the main text.  usage: chunk.py [limit_chars]
Entries {id, ctx, en, zh?, tm?}; tm = full-name glossary + NQ multi-word terms found in en. Skips ids already in out/c*.json."""
import sys, os, json, glob, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIM = int(sys.argv[1]) if len(sys.argv) > 1 else 14000
u = json.load(open('uniq.json')); info = json.load(open('info.json'))
full = json.load(open('fullnames.json'))
terms = {k: v for k, v in json.load(open('terms_nq.json')).items() if ' ' in k}
gl = {k: ' | '.join(v) for k, v in full.items() if ' ' in k}
for k, v in terms.items(): gl.setdefault(k, v)
keys = sorted(gl, key=len, reverse=True)
first = {}
for k in keys: first.setdefault(k.split(' ')[0], []).append(k)
WORD = re.compile(r"[A-Z][A-Za-z'\-]*")
def hints(s):
    out = {}
    for m in WORD.finditer(s):
        for k in first.get(m.group(0), ()):
            if s.startswith(k, m.start()) and not s[m.start() + len(k):m.start() + len(k) + 1].isalpha():
                out[k] = gl[k]; break
        if len(out) >= 12: break
    return out
done = set()   # translated, or assigned to a chunk an agent is already working on (KEEP=c001,c002,...)
for f in glob.glob('out/c*.json'): done |= set(json.load(open(f)))
keep = [x for x in os.environ.get('KEEP', '').split(',') if x]
for c in keep: done |= {str(e['id']) for e in json.load(open('chunks/%s.json' % c))}
todo = [i for i, s in enumerate(u) if s in info and str(i) not in done]
def table(i): return re.sub(r'_(localised|onscreen|description|title|text|name|tooltip).*', '', info[u[i]]['ctx'])
todo.sort(key=lambda i: (table(i), i))
for f in glob.glob('chunks/c*.json'):
    if os.path.basename(f)[:-5] not in keep: os.remove(f)
cur, size, n = [], 0, 0
start = max([int(os.path.basename(f)[1:4]) for f in glob.glob('out/c*.json') + glob.glob('chunks/c*.json')] + [0])
def flush():
    global cur, size, n
    if cur:
        n += 1; json.dump(cur, open('chunks/c%03d.json' % (start + n), 'w'), ensure_ascii=False, indent=0)
    cur, size = [], 0
for i in todo:
    s = u[i]; e = {'id': i, 'ctx': info[s]['ctx'], 'en': s}
    if info[s]['zh']: e['zh'] = info[s]['zh']
    h = hints(s)
    if h: e['tm'] = h
    cur.append(e); size += len(s) * 1.0 + len(info[s]['zh']) * 0.5 + 40
    if size >= LIM: flush()
flush()
print('chunks', n, 'entries', len(todo))
