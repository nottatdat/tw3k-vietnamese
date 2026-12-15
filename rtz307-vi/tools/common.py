import re,glob,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import pack
HAN=re.compile('[㐀-鿿]'); STR=re.compile(r'"((?:\\.|[^"\\\n])*)"')
def lua_strings(txt):
    """yield (match, inner) for double-quoted literals with Han chars, outside -- comments"""
    for m in STR.finditer(txt):
        ls=txt.rfind('\n',0,m.start())+1; pre=txt[ls:m.start()]
        if '--' in pre and not pre.count('"')%2: continue
        if HAN.search(m.group(1)): yield m, m.group(1)
def loc_rows(path): return pack.read_loc(open(path,'rb').read())
