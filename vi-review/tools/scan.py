"""Scan each launcher playset for text the player would still see untranslated.
Resolution: per file path the top-most pack wins; per loc key the first file in sorted-path order wins
(TW3K behaviour seen in game).  Vanilla loc = data/local_en*.pack (game language is English).
Writes scan/<playset>.json with: loc_han, loc_en_mod, loc_en_vanilla, lua_han, xml_han, db_han, compressed.
usage: python3 -I tools/scan.py [playset ...]"""
import sys, os, re, json, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'hx25-vi', 'tools'))
import pack
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = '/mnt/data/SteamLibrary/steamapps/compatdata/779340/pfx/drive_c/users/steamuser/AppData/Roaming/The Creative Assembly/Launcher'
D = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data'
HAN = re.compile('[\u3400-\u9fff\U00020000-\U0003FFFF]')
VI = re.compile('[àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]', re.I)
WORD = re.compile(r'\b[A-Za-z]{3,}\b')
LUASTR = re.compile(r'"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'')

def english(t):
    if VI.search(t) or HAN.search(t): return False
    t2 = re.sub(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|%\S+|\{[^}]*\}', ' ', t)
    if re.fullmatch(r'[\w./\\:-]*', t2.strip()): return False  # keys, paths
    return len(WORD.findall(t2)) >= 2

def dbhan(d):
    """Han strings in a db table: UTF-8 runs, or u16-length-prefixed UTF-16LE strings that are not ASCII junk."""
    out = [m.decode('utf8', 'ignore') for m in re.findall(rb'(?:[\xe3-\xe9][\x80-\xbf]{2}){2,}', d)]
    import struct
    for m in re.finditer(rb'(?:[\x00-\xff][\x4e-\x9f]){2,}', d):
        o = m.start() - 2
        if o < 0: continue
        L, = struct.unpack_from('<H', d, o)
        if not 2 <= L <= 300 or o + 2 + 2 * L > len(d): continue
        t = d[o + 2:o + 2 + 2 * L].decode('utf-16le', 'ignore')
        han = sum(1 for c in t if '\u3400' <= c <= '\u9fff')
        junk = sum(1 for i in range(0, 2 * L, 2) if 0x20 <= d[o + 2 + i] <= 0x7e and 0x20 <= d[o + 3 + i] <= 0x7e)
        if han >= 2 and junk <= L // 3: out.append(t)
    return out

moddata = json.load(open(f'{L}/20190104-moddata.dat'))
where = {m['uuid']: m['packfile'].replace('S:/', '/mnt/data/SteamLibrary/') for m in moddata}
playsets = json.load(open(f'{L}/playsets.json'))
playsets = playsets if isinstance(playsets, list) else playsets.get('playsets', playsets)

van = {}
for p in sorted(os.listdir(D)):
    if p.startswith('local_en') and p.endswith('.pack'):
        _, es = pack.read_pack(f'{D}/{p}')
        for e in es:
            if e[0].endswith('.loc') and not e[2]:
                for k, v, _ in pack.read_loc(pack.get(f'{D}/{p}', e)): van.setdefault(k, v)

want = sys.argv[1:]
os.makedirs(f'{W}/scan', exist_ok=True)
for ps in playsets:
    name = ps['name']
    if want and name not in want: continue
    files = {}  # path(lower) -> (pack path, entry, pack uuid)
    comp = collections.Counter()
    for uuid in ps['mods']:
        pp = where.get(uuid)
        if not pp or not os.path.exists(pp): print(name, 'missing', uuid); continue
        _, es = pack.read_pack(pp)
        for e in es:
            k = e[0].lower().replace('/', '\\')
            if k in files: continue
            if e[2]:
                if k.endswith(('.loc', '.lua', '.xml')) or k.startswith('db\\'): comp[uuid] += 1
                continue
            files[k] = (pp, e, uuid)
    # loc
    final = {}; src = {}
    for path in sorted(p for p in files if p.endswith('.loc')):
        pp, e, uuid = files[path]
        for k, v, _ in pack.read_loc(pack.get(pp, e)):
            if k not in final: final[k] = v; src[k] = (uuid, path)
    for k, v in van.items():
        if k not in final: final[k] = v; src[k] = ('local_en', '')
    rep = {'loc_han': [], 'loc_en_mod': [], 'loc_en_vanilla': [], 'lua_han': [], 'xml_han': [], 'db_han': [],
           'compressed': dict(comp)}
    for k, v in final.items():
        if k.startswith('names_alt_'): continue
        if HAN.search(v): rep['loc_han'].append([k, v, *src[k]])
        elif english(v):
            (rep['loc_en_vanilla'] if src[k][0] == 'local_en' else rep['loc_en_mod']).append([k, v, *src[k]])
    for path, (pp, e, uuid) in files.items():
        if e[1] > 30_000_000: continue
        if path.endswith('.lua') or path.endswith('.xml') or path.startswith('db\\'):
            d = pack.get(pp, e)
            if path.startswith('db\\'):
                hits = dbhan(d)
                if hits: rep['db_han'].append([uuid, path, len(hits), hits[:6]])
                continue
                hits = re.findall(r'[\u3400-\u9fff][\u3400-\u9fff\uff00-\uffef\u3000-\u303f\w ]{0,40}', t)
                if hits: rep['db_han'].append([uuid, path, len(hits), hits[:5]])
                continue
            try: s = d.decode('utf8')
            except UnicodeDecodeError: continue
            if not HAN.search(s): continue
            if path.endswith('.lua'):
                code = re.sub(r'--\[(=*)\[.*?\]\1\]', '', s, flags=re.S)
                code = re.sub(r'--[^\n]*', '', code)
                lits = [a or b for a, b in LUASTR.findall(code)]
                lits = [x for x in lits if HAN.search(x)]
                if lits: rep['lua_han'].append([uuid, path, len(lits), lits[:8]])
            else:
                lits = [x for x in re.findall(r'="([^"]*)"', s) if HAN.search(x)]
                lits += [x.strip() for x in re.findall(r'>([^<]+)<', s) if HAN.search(x)]
                if lits: rep['xml_han'].append([uuid, path, len(lits), lits[:8]])
    json.dump(rep, open(f'{W}/scan/{name.replace(" ", "_")}.json', 'w'), ensure_ascii=False, indent=1)
    print(f"{name}: loc_han={len(rep['loc_han'])} loc_en_mod={len(rep['loc_en_mod'])} loc_en_vanilla={len(rep['loc_en_vanilla'])} "
          f"lua_han={len(rep['lua_han'])} files/{sum(x[2] for x in rep['lua_han'])} lits xml_han={len(rep['xml_han'])} "
          f"db_han={len(rep['db_han'])} compressed={dict(comp)}")
