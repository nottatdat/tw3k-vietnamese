import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pack
W='/mnt/data/SteamLibrary/steamapps/workshop/content/779340'
D='/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data'
IDS='2281892119 3580632759 2943131838 3240150507 2875547086 3010906135 3413493195 2792891564 2436256199 2744887602 1812159400 1836381931 2236951583 3452956179 3339975563 3566484907 2423136085'.split()
van={}
for p in sorted(os.listdir(D)):
    if p.startswith('local_en') and p.endswith('.pack'):
        t,es=pack.read_pack(D+'/'+p)
        for e in es:
            if e[0].endswith('.loc'):
                for k,v,_ in pack.read_loc(pack.get(D+'/'+p,e)): van[k]=v
print('vanilla en keys',len(van))
for i in IDS:
    for p in os.listdir(W+'/'+i):
        if not p.endswith('.pack'): continue
        path=W+'/'+i+'/'+p; t,es=pack.read_pack(path)
        c=collections.Counter(); new=chg=same=0; comp=0
        for e in es:
            ext=os.path.splitext(e[0])[1].lower(); c[ext]+=1
            if e[2]: comp+=1; continue
            if ext=='.loc':
                for k,v,_ in pack.read_loc(pack.get(path,e)):
                    if k not in van: new+=1
                    elif van[k]!=v: chg+=1
                    else: same+=1
        print(f'{i} {p}: files={len(es)} comp={comp} loc new={new} changed={chg} same={same} lua={c[".lua"]} twui={c[".xml"]} tables={sum(1 for e in es if e[0].startswith("db"))}')
