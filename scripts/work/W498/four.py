"""Four-way alignment, exact masked permutations and free-stop witness."""
from collections import Counter
from functools import lru_cache
import itertools
import json
import math
import time
from screen import read, IDS, LATE, DIR, OUT, ORDERS, FACT, rng, events, signature, evaluate
from replay import getpacket, NAMES

STARTS = dict(E3=58,**LATE)


def exact(pool,left,first,before,after,target):
    # left unmasked cells, then a fixed block, then the remaining unmasked cells
    # first is the fixed predecessor, before/after are the fixed block's ends
    spec = (before,after,target)
    assert len(set(spec))==3 and 0<left<len(pool)
    counts = Counter(pool)
    special = tuple(counts.pop(x,0) for x in spec)
    h = Counter(counts.values())
    hist = tuple(h[i] for i in range(1,max(counts.values(),default=0)+1))
    # prev 0..2 is a distinguished symbol; -k is an ordinary symbol with k remaining
    prev = spec.index(first) if first in spec else -counts[first] if counts[first] else 3

    @lru_cache(None)
    def f(i,h,s,p):
        if i==len(pool):
            return 1,0,0
        if i==left:
            if p==0:
                return 0,0,0
            den,_,_ = f(-1,h,s,1)
            return den,den*int(s[2]>0),g(h,s,1)
        if i==-1:
            i=left
        den=hit=immediate=0
        for j,c in enumerate(s):
            if c and p!=j:
                t = s[:j]+(c-1,)+s[j+1:]
                a,b,d = f(i+1,h,t,j)
                den+=a
                hit+=b
                immediate+=d
        for j,c in enumerate(h):
            ways=c-(p==-j-1)
            if ways>0:
                t=list(h)
                t[j]-=1
                if j:
                    t[j-1]+=1
                a,b,d=f(i+1,tuple(t),s,-j if j else 3)
                den+=ways*a
                hit+=ways*b
                immediate+=ways*d
        return den,hit,immediate

    def g(h,s,p):
        return f(left+1,h,(s[0],s[1],s[2]-1),2)[0] if s[2] else 0
    z = f(0,hist,special,prev)
    f.cache_clear()
    return z


def controls():
    tested=0
    for pool in ([0,1,1,2,2,3,3],[2,2,3,4,4,4],[0,0,1,2,3,3,4]):
        for left in (1,3,len(pool)-1):
            for first in range(6):
                d=h=t=0
                for a in set(itertools.permutations(pool)):
                    y=(first,)+a[:left]+(0,1)+a[left:]
                    if all(u!=v for u,v in zip(y,y[1:])):
                        d+=1
                        h+=2 in a[left:]
                        t+=2==a[left]
                assert (d,h,t)==exact(pool,left,first,0,1,2)
                tested+=1
    print('tiny masked controls',tested,flush=True)


def returns(x):
    return evaluate(events(0,x,signature(x)[1]))[1]


def draw(x,a,b,r):
    free = x[24:a]+x[b:]
    while True:
        r.shuffle(free)
        z=x[:24]+free[:a-24]+x[a:b]+free[a-24:]
        if all(u!=v for u,v in zip(z,z[1:])):
            assert Counter(z)==Counter(x)
            return z


def scores(words):
    def score(o):
        return words.count(o) if set(words)<={o,o[:3]} else -1
    return (sum(w in ('ULD',FACT) for w in words),score(FACT),max(map(score,ORDERS)))


def edit(x,y):
    prev=list(range(len(y)+1))
    for i,c in enumerate(x):
        row=[i+1]
        for j,d in enumerate(y):
            row.append(min(row[-1]+1,prev[j+1]+1,prev[j]+int(c!=d)))
        prev=row
    return prev[-1]


def windows(x):
    hist=Counter()
    for a in range(len(x)):
        w=returns(x[a:])
        for b in range(a+1,len(x)+1):
            y=x[a:b]
            table=sorted(set(y),key=y.index)
            times=sorted((y.index(v,y.index(v)+1),IDS[i]) for i,v in enumerate(table) if i in IDS and y.count(v)>1)
            s=''.join(d for _,d in times)
            assert w.startswith(s)
            hist[s]+=1
    dist={w:min(edit(w,t) for t in (FACT,'ULD')) for w in hist}
    m=min(dist.values())
    return dict(counts=hist,minimum=m,nearest=sorted(w for w,n in dist.items() if n==m))


def main():
    start=time.monotonic()
    controls()
    p=read()
    other=dict(zip(NAMES,getpacket()))
    result=dict(windows=windows(other['W2']),panels={},nulls={})
    print('windows',result['windows'])
    observed=[]
    cores=[]
    for k,a in STARTS.items():
        x=p[k]
        s,t=signature(x[a:])
        y=other[k][a:]
        assert s==[sorted(set(y),key=y.index).index(v) for v in y]
        cores.append(signature(y[4:32])[0])
        e=events(0,y,t)
        w=returns(y)
        observed.append(w)
        assert returns(y[:32])=='ULD'
        assert w==('ULDR' if y[11] in y[32:] else 'ULD')
        den,hit,imm=exact(x[24:a]+y[32:],a-24,x[23],y[0],y[31],y[11])
        result['panels'][k]=dict(events=e,labels={IDS[i]:v for v,i in t.items() if i in IDS},
            return_word=w,counts=[den,hit,imm],p=hit/den,immediate=imm/den)
        print(k,e,hit/den,imm/den,flush=True)
    assert all(c==cores[0] for c in cores)
    print('exact vector probability',math.prod(z['p'] if z['return_word']==FACT else 1-z['p'] for z in result['panels'].values()))
    for arm,lo,hi in [('four28',4,32),('four32',0,32),('four35',0,35)]:
        hist=[Counter() for _ in range(3)]
        matches=0
        hits=Counter()
        for i in range(999):
            r=rng(arm,i)
            words=[]
            for k,a in STARTS.items():
                y=draw(p[k],a+lo,a+hi,r)[a:]
                w=returns(y)
                words.append(w)
                if lo==0:
                    assert w==('ULDR' if y[11] in y[32:] else 'ULD')
                if w==FACT:
                    hits[k]+=1
            matches+=words==observed
            for z,h in zip(scores(words),hist):
                h[z]+=1
        result['nulls'][arm]=dict(exact=matches,hist=hist,hits=hits)
        print(arm,matches,hist,hits)
    (OUT/'four.json').write_text(json.dumps(result,indent=2)+'\n')
    print(time.monotonic()-start)


if __name__=='__main__':
    main()
