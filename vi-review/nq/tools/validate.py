"""Validate worker outputs out/cNNN.json against chunks/cNNN.json.
Rejects (entry dropped, NQ kept): unknown id, empty, Han/fullwidth chars, token multiset differs from both vi and en,
digit multiset differs from both, leading/trailing whitespace changed, unchanged text.
Flags (kept, listed for spot-check): English words left, big length change.
writes accepted/cNNN.json; prints a summary. usage: python3 -I tools/validate.py [cNNN ...]  (default: all outs)"""
import json, re, os, sys, glob, collections as C
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|%[-+]?[a-zA-Z0-9]|\\n|\n')
D = re.compile(r'\d+')
EN = re.compile(r'\b(the|and|of|your|you|with|this|that|from|will|is|are|have|has)\b')
os.makedirs(f'{N}/accepted', exist_ok=True)
names = sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{N}/out/c[0-9][0-9][0-9].json'))
tot = C.Counter()
for c in names:
    ch = {e['id']: e for e in json.load(open(f'{N}/chunks/{c}.json'))}
    try: o = json.load(open(f'{N}/out/{c}.json'))
    except Exception as ex: print(c, 'UNREADABLE', ex); continue
    ok, bad, flag = {}, [], []
    for k, v in o.items():
        e = ch.get(k)
        why = None
        if e is None: why = 'id'
        elif not isinstance(v, str) or not v.strip(): why = 'empty'
        elif v == e['vi']: continue
        elif re.search('[㐀-鿿！？：，（）；]', v): why = 'han'
        elif C.Counter(T.findall(v)) != C.Counter(T.findall(e['vi'])) and C.Counter(T.findall(v)) != C.Counter(T.findall(e['en'])): why = 'tokens'
        elif C.Counter(D.findall(v)) != C.Counter(D.findall(e['vi'])) and C.Counter(D.findall(v)) != C.Counter(D.findall(e['en'])): why = 'digits'
        elif (v[:len(v) - len(v.lstrip())] != e['vi'][:len(e['vi']) - len(e['vi'].lstrip())] or
              v[len(v.rstrip()):] != e['vi'][len(e['vi'].rstrip()):]) and (v[len(v.rstrip()):] != e['en'][len(e['en'].rstrip()):]):
            v = e['vi'][:len(e['vi']) - len(e['vi'].lstrip())] + v.strip() + e['vi'][len(e['vi'].rstrip()):]   # restore outer spaces
        if why: bad.append((k, why)); continue
        ok[k] = v
        if EN.search(T.sub('', v)) or (len(e['vi']) > 20 and not 0.45 < len(v) / len(e['vi']) < 2.2): flag.append(k)
    json.dump(ok, open(f'{N}/accepted/{c}.json', 'w'), ensure_ascii=False, indent=0)
    tot['chunks'] += 1; tot['entries'] += len(ch); tot['changed'] += len(ok); tot['rejected'] += len(bad)
    print(c, f'{len(ok)}/{len(ch)} changed', 'rejected', bad[:8], 'flagged', len(flag), flag[:6])
print(dict(tot))
