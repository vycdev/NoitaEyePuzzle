"""Exact order-only sensitivity with physical no-double constraints."""
import itertools as it,json,time
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from math import factorial,prod
import screen as s
import replay as r


def count(body,ids,common,reject):
    vals=Counter(body[i] for i in ids)
    blocked=[set(body[j] for j in (i-1,i+1) if 0<=j<len(body) and j not in ids)
             if reject else set() for i in ids]
    private=tuple(v for v in vals if v not in common)
    restricted=tuple(v for v in private if vals[v]>1 or any(v in h for h in blocked))
    singles=len(private)-len(restricted)
    limits=tuple(vals[v] for v in restricted)
    @lru_cache(None)
    def ways(pattern,left,free,last):
        if not pattern: return 1
        link,banned=pattern[0]
        n=free*ways(pattern[1:],left,free-1,None) if free else 0
        for j,c in enumerate(left):
            if c and restricted[j] not in banned and not (link and last==j):
                n+=ways(pattern[1:],left[:j]+(c-1,)+left[j+1:],free,j)
        return n

    placements=Counter()
    marked=tuple(v for v in common for _ in range(vals[v]))
    for ix in it.combinations(range(len(ids)),len(marked)):
        idx=[i for i in range(len(ids)) if i not in ix]
        pat=tuple((bool(reject and t and ids[i]==ids[idx[t-1]]+1),
                   tuple(sorted(blocked[i].intersection(restricted)))) for t,i in enumerate(idx))
        weight=ways(pat,limits,singles,None)
        for word in sorted(set(it.permutations(marked))):
            if any(v in blocked[i] for i,v in zip(ix,word)): continue
            if reject and any(ids[i]+1==ids[j] and a==b for i,j,a,b in zip(ix,ix[1:],word,word[1:])): continue
            if weight: placements[tuple(zip(ix,word))]=weight
    if not reject: assert sum(placements.values())==factorial(len(ids))//prod(factorial(n) for n in vals.values())
    return placements


def toy():
    for body,ids in [([1,0,1,1,0,3,0,2],[1,2,3,4,5,6]),
                     ([2,0,2,1,3,2,0,1,4,0],[0,1,2,4,5,6,7,9])]:
        for c in [(0,),(1,2),(0,1)]:
            for reject in (True,False):
                hist=Counter()
                for w in set(it.permutations(body[i] for i in ids)):
                    z=body[:]
                    for i,t in zip(ids,w): z[i]=t
                    if reject and not s.legal(z): continue
                    hist[tuple((j,v) for j,v in enumerate(w) if v in c)]+=1
                assert hist==count(body,ids,c,reject)


def exact(data,reject):
    out=[]
    for p,body,ids,m in data:
        inv={v:u for u,v in m.items()}
        h=count(body,ids,[inv[1],inv[10]],reject)
        rows=[]
        for pairs,n in h.items():
            w=[-1 if p=='E3' else -2]*len(ids)
            for i,v in pairs: w[i]=m[v]
            rows.append((w,n))
        out.append(rows)
    hist=Counter()
    for (x,n),(y,t) in it.product(*out):
        a,d=s.score(x,y)
        hist[a-d]+=n*t
    return dict(ways=[sum(n for w,n in rows) for rows in out],
                hist=hist,p=str(Fraction(hist[1],sum(hist.values()))))


def mc(data):
    hit=0
    draws=Counter()
    for i in range(19999):
        g=s.rng('seam',i)
        seqs=[]
        for p,body,ids,m in data:
            z=body[:]
            vals=[body[j] for j in ids]
            while True:
                g.shuffle(vals)
                draws[p]+=1
                for j,v in zip(ids,vals): z[j]=v
                if all(z[j-1]!=z[j] for j in range(1,len(z))): break
            seqs.append([m[v] for v in vals])
        a,d=r.dp(*seqs)
        hit+=a>d
    return dict(draws=draws,hit=hit,p=(1+hit)/20000)


if __name__=='__main__':
    start=time.monotonic()
    toy()
    b=r.rebuild()
    _,cfg=r.geometry(b,200)
    c=cfg['P08R']
    data=[]
    for (p,idx),seq,m in zip(c[0],r.tokens(b,c),c[1:]):
        ids=[i for i,v in seq]
        for q,other in s.strata(b,cfg):
            if p==q and ids!=other: assert all(abs(i-j)>1 for i in ids for j in other)
        data.append((p,b[p],ids,m))
    out=dict(legal=exact(data,True),unrestricted=exact(data,False),mc=mc(data))
    assert out['unrestricted']['p']=='32/51'
    print(out,time.monotonic()-start)
    (s.OUT/'seam.json').write_text(json.dumps(out,indent=1)+'\n')
