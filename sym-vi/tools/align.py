"""Detect off-by-N drift in agent output: in sliding windows, compare how well vi lengths track zh lengths
at shift 0 vs shifts -3..3. Prints windows where a nonzero shift fits better."""
import json,glob,math,sys,os
def lens(s): return math.log(1+len(s.strip()))
def corr(a,b):
    n=len(a); ma=sum(a)/n; mb=sum(b)/n
    va=sum((x-ma)**2 for x in a); vb=sum((y-mb)**2 for y in b)
    if va==0 or vb==0: return 0
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(va*vb)
W=24
for f in sorted(glob.glob('chunks/c*.json')):
    o=f.replace('chunks','out')
    if not os.path.exists(o): continue
    c=json.load(open(f)); t=json.load(open(o))
    z=[lens(x['zh']) for x in c]; v=[lens(t.get(str(x['id']),'')) for x in c]
    hits=[]
    for s in range(0,len(c)-W,W//2):
        best=max(range(-3,4),key=lambda k: corr(z[s+3:s+W-3],v[s+3+k:s+W-3+k]) if 0<=s+3+k and s+W-3+k<=len(c) else -9)
        c0=corr(z[s+3:s+W-3],v[s+3:s+W-3])
        if best!=0:
            cb=corr(z[s+3:s+W-3],v[s+3+best:s+W-3+best])
            if cb-c0>0.25: hits.append((s,best,round(c0,2),round(cb,2)))
    if hits: print(f[-9:-5],len(c),hits)
