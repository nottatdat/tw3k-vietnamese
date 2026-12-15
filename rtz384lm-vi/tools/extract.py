import sys,os,json,glob,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *
PAT=re.compile(r'%[a-zA-Z.\-][*+\-?]|^\^|%-|\(\.[+*]\)|%%')
def skip_lua(s): return bool(PAT.search(s))
if __name__=='__main__':
    # append-only: keep the ids of earlier runs (out/c*.json is keyed by them)
    order=json.load(open('uniq.json')) if os.path.exists('uniq.json') else []; seen=set(order); n0=len(order)
    def add(s):
        if s not in seen: seen.add(s); order.append(s)
    for f in sorted(glob.glob('src/main/text/**/*.loc',recursive=True)):
        for k,t,tt in loc_rows(f):
            if HAN.search(t): add(t)
    skipped=[]
    for f in sorted(glob.glob('src/main/script/**/*.lua',recursive=True)):
        for m,s in lua_strings(open(f,encoding='utf8').read()):
            if skip_lua(s): skipped.append(s); continue
            add(s)
    json.dump(order,open('uniq.json','w'),ensure_ascii=False)
    print(len(order),'unique strings (new:',len(order)-n0,')',sum(map(len,order)),'chars; lua pattern strings kept zh:',len(skipped)); [print('  skip',x) for x in skipped]
