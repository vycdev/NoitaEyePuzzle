"""Audit conditional results by counting only paths with a specified final word."""
import itertools
from collections import Counter
from functools import lru_cache
import time
import json
from replay import OUT, getpacket, starts, decode


def count(paths,goals,fixed):
    @lru_cache(None)
    def visit(leg,i,prev,w):
        if any(not goals[j].startswith(w) for j in leg):
            return 0
        if len(leg)==3 and i==30:
            return visit((0,1),i,prev,w)*visit((2,),i,prev,w)
        if len(leg)==2 and i==34:
            return visit((0,),i,prev,w)*visit((1,),i,prev,w)
        x=paths[leg[0]]
        if i==len(x):
            return int(w==goals[leg[0]])
        n=len(set(x[:i]))
        if x[i] not in x[:i]:
            return visit(leg,i+1,n,w)
        ans=0
        for c in range(n):
            if c==prev:
                continue
            d=decode(c)
            ans+=visit(leg,i+1,c,w+d if d and d not in w else w)
        return ans
    if fixed:
        assert paths[0][:30]==paths[1][:30]==paths[2][:30]
        x=paths[0][:30]
        w=''.join(decode(c) for i,c in enumerate(x) if decode(c) and x[:i].count(c)==1)
        return visit((0,1,2),30,x[-1],w)
    return visit((0,1,2),0,-1,'')


def main():
    start=time.monotonic()
    prior=json.loads((OUT/'conditional.json').read_text())
    paths=[]
    for a,x in zip(starts,getpacket()[-3:]):
        y=x[a:]
        book=sorted(set(y),key=y.index)
        paths.append([book.index(v) for v in y])
    z=paths[0][:35]
    print('axes',[(sum(z.count(n*j)>0 for j in range(1,5)),sum(z.count(n*j)>1 for j in range(1,5))) for n in (25,5,1)])
    slots=Counter()
    idx=[i for i,c in enumerate(z) if z.index(c)!=i]
    for order in itertools.permutations(idx):
        t=z.copy()
        for i,j in zip(idx,order):
            t[i]=z[j]
        if sorted(set(t),key=t.index)!=list(range(max(t)+1)) or any(i==j for i,j in zip(t,t[1:])):
            continue
        w=''.join(decode(c) for i,c in enumerate(t) if decode(c) and t[:i].count(c)==1)
        slots[w+'/'+str(int(t[-1]==10))]+=1
    assert {k:2*n for k,n in prior['slots'].items()}==slots
    for fixed in (False,True):
        rec=prior[str(fixed)]
        total=1
        for x,a in zip(paths,[30 if fixed else 0,34,30]):
            for i in range(a,len(x)):
                if x[i] in x[:i]:
                    total*=max(x[:i])
        assert total==rec['denominator']
        for o,n in rec['orders'].items():
            counts=[count(paths,[o if mask&(1<<i) else o[:3] for i in range(3)],fixed) for mask in range(1,8)]
            assert sum(counts)==n
            if o=='ULDR':
                assert counts[0]==rec['counts']['observed']
    print('all fork and slot counts agree',time.monotonic()-start)


if __name__=='__main__':
    main()
