"""Extract the in-scope Chinese strings of Butian (207 Red Cliffs + 280 All-Stars + shared text).
Dormant start dates (211, 218, 225/228, 234, 249, 263) are left Chinese, except their frontend timeline rows
(campaign name / description, leader names), which go to a small hedge loc (FRONT_KEYS).
writes uniq.json [zh], where.json {zh: [files]}
usage: python3 -I tools/extract.py"""
import sys, os, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from luascope import decide
DORMANT = ('tongguan211', 'hanzhong218', 'beifa228', 'wuzhang234', 'gaopingling249', 'guijin263',
           'bf211_', 'bf218_', 'bf225_', 'bf234_', 'bf249_', 'bf263_')
FRONT_KEYS = ('campaigns_onscreen_name_', 'campaigns_description_', 'frontend_faction_leaders_localised_name_')
def dormant(f): return any(x in f.replace('\\', '/') for x in DORMANT)
DKEY = re.compile(r'ltv_?(211|217|218|225|228|234|249|263)|lt_?(tongguan211|hanzhong218|beifa228|wuzhang234|gaopingling249|guijin263)|bf(211|218|225|234|249|263)_')
def dormant_key(k): return bool(DKEY.search(k)) and not k.startswith(FRONT_KEYS)
PAT = re.compile(r'%[a-zA-Z.\-][*+\-?]|^\^|%-|\(\.[+*]\)|%%|\.-|\$$')
def skip_lua(s): return bool(PAT.search(s))
if __name__ == '__main__':
    W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(W)
    order = {}; skipped = []
    def add(s, f): order.setdefault(s, []).append(f) if f not in order.get(s, []) else None
    for f in sorted(glob.glob('src/main/text/**/*.loc', recursive=True)):
        dm = dormant(f)
        for k, t, tt in loc_rows(f):
            if HAN.search(t) and (k.startswith(FRONT_KEYS) or not (dm or dormant_key(k))): add(t, os.path.basename(f))
    for f in sorted(glob.glob('src/main/script/**/*.lua', recursive=True)):
        if dormant(f): continue
        d = open(f, encoding='utf8').read(); keep = decide(f, d)
        for m, s in lua_strings_all(d):
            if m.start() not in keep: continue
            if skip_lua(s): skipped.append((os.path.basename(f), s)); continue
            add(s, os.path.basename(f))
    for f in sorted(glob.glob('src/main/ui/**/*.xml', recursive=True)):
        for s in re.findall(r'\btext="([^"]*)"', open(f, encoding='utf8').read()):
            if HAN.search(s): add(s, os.path.basename(f))
    json.dump(list(order), open('uniq.json', 'w'), ensure_ascii=False)
    json.dump(order, open('where.json', 'w'), ensure_ascii=False)
    json.dump(skipped, open('lua_skipped.json', 'w'), ensure_ascii=False, indent=0)
    print(len(order), 'unique strings', sum(map(len, order)), 'chars; lua pattern strings kept zh:', len(skipped))
