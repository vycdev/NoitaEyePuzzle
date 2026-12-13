from common import *
from main import plant
from itertools import combinations_with_replacement
from bisect import bisect_right
from time import perf_counter

def median(bags):
    l=len(bags[0])
    layers=Counter((x,k) for bag in bags for x,n in Counter(bag).items() for k in range(n))
    selected=sorted(layers,key=lambda item:(-layers[item],item))[:l]
    target=sorted(x for x,k in selected)
    return l*len(bags)-sum(layers[item] for item in selected),target

def dp(bags):
    l=len(bags[0])
    scores=[0]+[10**5]*l
    for x in set().union(*bags):
        vals=[b.count(x) for b in bags]
        costs=[sum(max(v-k,0) for v in vals) for k in range(l+1)]
        scores=[min(scores[s-k]+costs[k] for k in range(s+1)) for s in range(l+1)]
    return scores[l]

def tiny():
    n=0
    for l in range(1,5):
        possible=list(combinations_with_replacement(range(3),l))
        targets=[Counter(t) for t in possible]
        for k in range(2,5):
            for bags in combinations_with_replacement(possible,k):
                best=min(sum(sum((Counter(b)-t).values()) for b in bags) for t in targets)
                assert best==median(bags)[0]==dp(bags)
                n+=1
    return n

def costs(y,sizes,tags,detail=False):
    at=0
    groups={}
    for l,x in zip(sizes,tags):
        groups.setdefault(x,[]).append(at)
        at+=l
    assert at==len(y)
    changes=words=types=0
    info=[]
    for x,l,i in zip(tags,sizes,accumulate([0]+sizes)):
        offsets=groups[x]
        if offsets[0]!=i or len(offsets)<2:continue
        bags=[bytes(sorted(y[t:t+l])) for t in offsets]
        c,target=median(bags)
        assert c==dp(bags)
        assert c==sum(sum((Counter(b)-Counter(target)).values()) for b in bags)
        m=len(bags)-max(Counter(bags).values())
        assert m==min(sum(b!=t for b in bags) for t in bags)
        changes+=c
        words+=m
        types+=bool(c)
        if detail:info.append([offsets,target,c,m])
    return [changes,words,types],info

def run():
    start=perf_counter()
    n=tiny()
    head,eye,_=eyes()
    data=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        totals,sizes,keys,windows=b.windows()
        for i in range(h,24,2):
            pos,neg,coords=plant(b,windows,head,i)
            for y,z,(r,u,m,*_) in zip(pos,neg,coords):
                lo=([0]+b.ends)[r-1]+u
                sl=slice(lo,lo+m)
                for col in keys:
                    assert costs(y,sizes[sl],col[sl])[0]==[0]*3
                    assert costs(z,sizes[sl],col[sl])[0]==[1]*3
        for t,win in enumerate(windows):
            a,p=divmod(t,9)
            hist=[Counter() for _ in range(3)]
            minima=[(999,) for _ in hist]
            for i,j,_ in win:
                vals,_=costs(eye[p],sizes[i:j],keys[a][i:j])
                for k,v in enumerate(vals):
                    hist[k][v]+=1
                    minima[k]=min(minima[k],(v,i,j))
            details=[]
            for v,i,j in minima:
                vals,info=costs(eye[p],sizes[i:j],keys[a][i:j],True)
                r=bisect_right(b.ends,i)
                details.append([r+1,i-([0]+b.ends)[r],j-i,vals,info])
            data.append(dict(hist=hist,witness=details))
            print(lang,t,[(v,hist[k][v]) for k,(v,i,j) in enumerate(minima)],flush=True)
    save('repair.json',dict(tiny=n,results=data,seconds=perf_counter()-start))
if __name__=='__main__':run()
