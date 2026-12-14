"""Small subsequence certificates independent of word widths and all inequalities."""
from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb
from bisect import bisect_left
import time,json
from screen import OUT
from replay import load,lines
from joint import options


def forward(x,y):
    # For each possible rank the earliest usable copy dominates all later copies.
    at=defaultdict(list)
    for i,c in enumerate(y):
        at[c].append(i)
    def walk(k,start,d):
        if k==len(x):
            return []
        limit=len(y)-len(x)+k
        if start>limit:
            return None
        c=x[k]
        if c=='.':
            rest=walk(k+1,start+1,d)
            return [start]+rest if rest is not None else None
        need=x[k:].count(c)
        for r in ([d[c]] if c in d else at):
            a=at[r]
            j=bisect_left(a,start)
            if j+need>len(a) or a[j]>limit:
                continue
            rest=walk(k+1,a[j]+1,{**d,c:r})
            if rest is not None:
                return [a[j]]+rest
    return walk(0,0,{})


def reverse(x,y):
    # Choose literal positions right to left. Use the already fixed positions
    # directly, bounding the next choice by remaining occurrences on the left.
    def place(i,end,t):
        if i<0:
            return t
        if x[i]=='.':
            return place(i-1,end-1,[end-1]+t)
        j=x.find(x[i],i+1)
        for b in range(end-1,i-1,-1):
            if j>=0 and y[b]!=y[t[j-i-1]]:
                continue
            if y[:b].count(y[b])<x[:i].count(x[i]):
                continue
            answer=place(i-1,b,[b]+t)
            if answer is not None:
                return answer
    return place(len(x)-1,len(y),[])


def valid(x,y,p):
    return len(p)==len(x) and sorted(set(p))==list(p) and min(p)>=0 and max(p)<len(y) and all(
        x[i]=='.' or x[i]!=x[j] or y[p[i]]==y[p[j]] for i,j in combinations(range(len(x)),2))


def verify(x,y):
    a=forward(x,y)
    b=reverse(x,y)
    assert (a is None)==(b is None)
    if a is not None:
        assert valid(x,y,a) and valid(x,y,b)
    return a


def main():
    start=time.perf_counter()
    checks=0
    for x in ('A.A','AB.AB','AABA','AB.AB.','AA..A'):
        for y in product(range(3),repeat=7):
            assert (verify(x,y) is not None)==any(valid(x,y,p) for p in combinations(range(7),len(x)))
            checks+=1
    out=dict(tiny=checks)
    src=lines()
    for n,x in [(2984,'SI..S.'+'LIS.S.MNL.L.MN'),(2985,'LIS.S.MNL.LAMN'+'M..IMAM.')]:
        group=sum([src[i] for i in range(n,n+3)],[])
        assert len(x)==2*len(group)
        for i,w in enumerate(group):
            for t in options(w):
                for a,c in zip(x[2*i:2*i+2],(t[0],t[-1])):
                    assert a=='.' or a==c
        fixture=[i+20 if c=='.' else x.index(c) for i,c in enumerate(x)]
        assert verify(x,fixture) is not None
        fixture[x.rindex('S')]=82
        assert verify(x,fixture) is None
        out[n]={'pattern':x,'total':0,'body_witnesses':{}}
        for name,row in load().items():
            out[n]['total']+=comb(len(row),len(x))
            answer=verify(x,row)
            if answer is not None:
                out[n]['body_witnesses'][name]=[a+1 for a in answer]
        print(n,out[n],flush=True)
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (OUT/'order.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
