"""Build the layered translation memory for Song-Yuan-Ming (zh -> vi), all read-only from other projects:
  tm_base  (vanilla via NQ, hx25-vi/tm_base.json)
  < tm384  (rtz384lm-vi/tm384.json, with vi-review/final/384.json restyle applied)
  < tm_ming (hx25-vi/tm_ming.json, with vi-review/final/ming.json {old vi: new vi} applied)
  < hx25   (the exact strings hx25's build ships: TM < out n/c/r < fixes.json < vi-review/final/hx25.json, post-processed)
writes tm.json {zh: vi} and tm_hx25.json (the hx25 layer alone, used for name consistency)
usage: python3 -I tools/tm_build.py"""
import json, os, re, sys, glob, collections, unicodedata
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.dirname(W)
HAN = re.compile('[㐀-鿿]')
nfc = lambda s: unicodedata.normalize('NFC', s)
TAG = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]')
NUM = re.compile(r'\d+')
def ok(s, v):
    return v and not HAN.search(v) and sorted(TAG.findall(s)) == sorted(TAG.findall(v))

base = json.load(open(f'{P}/hx25-vi/tm_base.json'))
t384 = json.load(open(f'{P}/rtz384lm-vi/tm384.json'))
f384 = json.load(open(f'{P}/vi-review/final/384.json'))
for k in t384:
    if k in f384: t384[k] = f384[k]
ming = json.load(open(f'{P}/hx25-vi/tm_ming.json'))
fming = json.load(open(f'{P}/vi-review/final/ming.json'))
for k, v in ming.items():
    if v in fming: ming[k] = fming[v]

# --- hx25: replay its build's translation table (same order and post-processing as hx25-vi/tools/build.py)
H = f'{P}/hx25-vi'
texts = json.load(open(f'{H}/uniq.json')); idx = {s: i for i, s in enumerate(texts)}
tm0 = {}
for f in (f'{H}/tm_base.json', f'{P}/rtz384lm-vi/tm384.json', f'{H}/tm_ming.json'): tm0.update(json.load(open(f)))
tr = {i: tm0[s] for i, s in enumerate(texts) if s in tm0}
for f in sorted(glob.glob(f'{H}/out/n*.json')) + sorted(glob.glob(f'{H}/out/c*.json')) + sorted(glob.glob(f'{H}/out/r*.json')):
    for k, v in json.load(open(f)).items(): tr[int(k)] = v
for zh, vi in json.load(open(f'{H}/fixes.json')).items():
    if zh in idx: tr[idx[zh]] = vi
FINAL = json.load(open(f'{P}/vi-review/final/hx25.json'))
for i, s in enumerate(texts):
    if s in FINAL and i in tr: tr[i] = FINAL[s]
UP = 'A-ZĐÂĂÊÔƠƯÁÀẢÃẠẤẦẨẪẬẮẰẲẴẶÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ'
CAPS = re.compile(r'(?<![\w])([%s]{2,}(?:[ ][%s]{2,})*)(?![\w])' % (UP, UP))
KEEP = re.compile(r'^(?:[IVXLC]+|AI|ERROR|SS|NPC|DLC|CEO|UI|MP|HP|OK|ID|CQI|TM|LOG)$')
CUR = ['']
def decap(m):
    w = m.group(1)
    if all(KEEP.match(x) or x in CUR[0] for x in w.split()): return w
    s = m.string[:m.start()].rstrip(' "“«')
    low = w.lower()
    return low[0].upper() + low[1:] if (not s or s[-1] in '\n[(（:：.!?。|｜·' or s.endswith('\\n')) else low
hx = {}
for k, v in tr.items():
    src = texts[k]
    if re.match(r'https?://', src): continue
    v = nfc(v)
    if '\n' in src and '\\n' not in src: v = v.replace('\\n', '\n')
    if '[[col' not in src and '[[col:red]][' in v:
        v = re.sub(r'\[\[col:red\]\]\[(Trọng giáp|Giáp nặng)\]\[\[/col\]\]', lambda m: m.group(1).lower(), v)
    CUR[0] = src; v = CAPS.sub(decap, v)
    if '派系声望' in src: v = re.sub(r'(?i)\b(u)y vọng thế lực|\b(d)anh vọng thế lực', lambda m: ('U' if (m.group(1) or m.group(2)).isupper() else 'u') + 'y vũ thế lực', v)
    if '部曲' in src and re.search(r'[+\-]\d', src):
        v = re.sub(r'\b(B|b)ộ khúc', lambda m: ('C' if m.group(1) == 'B' else 'c') + 'ánh quân', v)
    for _z, _lab in (('侧重风格：', 'Lối chơi tập trung: '), ('初始难度：', 'Khởi đầu: ')):   # hx25 build (NQ review labels)
        if src.startswith(_z): v = _lab + re.sub(r'^[^:：\[]{1,40}[:：]\s*', '', v, count=1)
    if ok(src, v): hx[src] = v

tm = {}
for layer, name in ((base, 'base'), (t384, '384'), (ming, 'ming'), (hx, 'hx25')):
    n = 0
    for k, v in layer.items():
        v = nfc(v)
        if HAN.search(k) and ok(k, v): tm[k] = v; n += 1
    print(f'{name:5s} {n}')
json.dump(tm, open(f'{W}/tm.json', 'w'), ensure_ascii=False)
json.dump(hx, open(f'{W}/tm_hx25.json', 'w'), ensure_ascii=False)
print('tm.json', len(tm), '| tm_hx25.json', len(hx))
