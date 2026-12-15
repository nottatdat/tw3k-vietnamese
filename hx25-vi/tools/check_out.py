import json,glob,re,collections,os
u=json.load(open('uniq.json'))
H=re.compile('[\u3400-\u9fff]'); TAG=re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|\\n|\n|%[sd1-9%]'); NUM=re.compile(r'\d+')
done=0; issues=collections.Counter()
for f in sorted(glob.glob('chunks/c*.json')):
    o=f.replace('chunks','out')
    if not os.path.exists(o): continue
    i={str(e['id']) for e in json.load(open(f))}; d=json.load(open(o)); done+=1
    miss=len(i-set(d)); han=tag=num=0
    for k,v in d.items():
        s=u[int(k)]; v2=v.replace('\\n','\n') if '\n' in s and '\\n' not in s else v
        han+=bool(H.search(v)); tag+=sorted(TAG.findall(s))!=sorted(TAG.findall(v2))
        num+=bool(collections.Counter(NUM.findall(s))-collections.Counter(NUM.findall(v)))
    if miss or han or tag or num: print(f[-9:-5],'missing',miss,'han',han,'tags',tag,'nums',num)
print('chunks done',done,'of',len(glob.glob('chunks/c*.json')))
