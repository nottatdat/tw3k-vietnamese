"""Historical character full names from vanilla db character_generation_templates (no schema needed):
scan each table file for <u16 len><ascii key><i32 forename id><i32 family id> where both ids are names_name rows.
writes templates.json {template key: [family_id, forename_id]}"""
import sys, os, json, struct, re
sys.path.insert(0, 'hx25-vi/tools'); import pack
D = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/'
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = json.load(open(f'{N}/base.json'))
ids = {int(k[len('names_name_'):]) for k in b if k.startswith('names_name_')}
T = 'db\\character_generation_templates_tables\\'
out = {}
for p in sorted(os.listdir(D)):
    if not p.endswith('.pack') or p.startswith('local_') or not p.startswith(('data', 'database')): continue
    _, es = pack.read_pack(D + p)
    for e in es:
        if not e[0].startswith(T) or e[2]: continue
        d = pack.get(D + p, e)
        for m in re.finditer(rb'3k_[a-z0-9_]{6,120}', d):
            o = m.start()
            if o < 2 or struct.unpack_from('<H', d, o - 2)[0] != m.end() - o: continue
            if m.end() + 8 > len(d): continue
            o = m.end(); vals = []
            for _ in range(2):
                if d[o] == 1: vals.append(struct.unpack_from('<i', d, o + 1)[0]); o += 5
                else: vals.append(0); o += 1
            fo, fa = vals
            if fo in ids and (fa in ids or fa == 0):
                out[m.group(0).decode()] = [fa, fo]
json.dump(out, open(f'{N}/templates.json', 'w'), indent=0)
print('templates', len(out), 'historical', sum('historical' in k or 'hero' in k for k in out))
