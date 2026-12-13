"""Shared remaining inventory means a common prefix multiset, order ignored."""
from verify import *
from itertools import product
from functools import lru_cache

@lru_cache(None)
def masks(row,t):
    b=bodies
    pool=list(row)*t
    domains={}
    for v in product(range(t+1),repeat=len(row)):
        if sum(v)==len(pool):continue
        skipped=[a for a,n in zip(row,v) for _ in range(n)]
        pattern=0
        for i,w in enumerate(b):
            if pads(skipped+list(w),list(row),False,t):pattern|=1<<i
        if pattern:domains.setdefault(pattern,skipped)
    return domains

def admissible(row,t):
    flags=0
    for m in masks(row,t):
        j=m
        while j:
            flags|=1<<j
            j=(j-1)&m
    return flags

def replay(rows,groups,strict=0):
    assert len(rows)==27 and sorted(sum(rows,[]))==list(range(83))
    assert sorted(x for g in groups for x in range(9) if g>>x&1)==list(range(9))
    pref=[]
    for j,row in enumerate(rows):
        choices=[]
        for group in groups:
            t=1 if j<strict else 2
            prefix=next(p for m,p in masks(tuple(row),t).items() if m&group==group)
            for i,w in enumerate(bodies):
                if group>>i&1:
                    word=prefix+[x for x in w if x in row]
                    size=t*len(row)
                    for a in range(0,len(word),size):
                        block=word[a:a+size]
                        missing=list((Counter(row*t)-Counter(block)).elements())
                        assert sorted(block+missing)==sorted(row*t)
            choices.append(prefix)
        pref.append(choices)
    return pref

@lru_cache(None)
def partitions(n):
    if not n:return [()]
    pivot=n&-n
    s=n
    out=[]
    while s:
        if s&pivot:
            out.extend((s,)+p for p in partitions(n^s))
        s=(s-1)&n
    return out

@lru_cache(None)
def direct(row,t):
    # For each cut, require all local triple intervals separated and
    # enough first slots for the coordinatewise maximum across the group.
    L=len(row)*t
    local=[]
    for w in bodies:
        v=[x for x in w if x in row]
        poss={}
        for h in range(1,L+1):
            if any(max(Counter(v[i:i+L]).values())>t for i in range(h,len(v),L)):continue
            cnt=[v[:h].count(a) for a in row]
            if max(cnt)<=t:poss[h]=cnt
        local.append(poss)
    result=0
    for s in range(1,512):
        group=[local[i] for i in range(9) if s>>i&1]
        for h in set.intersection(*(set(g) for g in group)):
            if sum(max(c) for c in zip(*(g[h] for g in group)))<=h:
                result|=1<<s
                break
    return result

def sparse():
    t0=time.monotonic()
    out=[]
    profiles=Counter()
    for rows in load('strict_list')['covers']:
        ok=(1<<512)-2
        for j,r in enumerate(rows):
            t=1 if j<24 else 2
            flags=admissible(tuple(r),t)
            assert flags==direct(tuple(r),t)
            ok&=flags
        @lru_cache(None)
        def solve(m):
            if not m:return (0,())
            opts=[]
            s=m
            while s:
                if s&m&-m and ok>>s&1:
                    cost,ps=solve(m^s)
                    opts.append((1+cost,(s,)+ps))
                s=(s-1)&m
            return min(opts)
        n,groups=solve(511)
        allvalid=[p for p in partitions(511) if all(ok>>s&1 for s in p)]
        assert n==min(map(len,allvalid))
        out.append(dict(n=n,groups=groups,ways=sum(len(p)==n for p in allvalid),
                        prefixes=replay(rows,groups,24)))
        profiles[n]+=1
    print(profiles,len(partitions(511)),flush=True)
    save('sparse_stocks',dict(records=out,profile=profiles,seconds=time.monotonic()-t0))

def pairs():
    t=time.monotonic()
    graph={s:[0]*83 for s in range(1,512)}
    for row in combinations(range(83),2):
        flags=direct(row,2)
        a,b=row
        while flags:
            bit=flags&-flags
            flags-=bit
            g=graph[bit.bit_length()-1]
            g[a]|=1<<b
            g[b]|=1<<a
    out=[]
    for p in partitions(511):
        if len(p)!=2:continue
        g=[a&b for a,b in zip(graph[p[0]],graph[p[1]])]
        independent=0
        for x in sorted(range(83),key=lambda j:g[j].bit_count()):
            if not g[x]&independent:independent|=1<<x
        out.append((independent.bit_count(),p,sum(x.bit_count() for x in g)//2))
    print(sorted(out)[:10],Counter(x for x,_,_ in out))
    save('stock_pairs',dict(records=sorted(out),seconds=time.monotonic()-t))

bodies=csv_bodies()
if __name__=='__main__':
    if 'pairs' in sys.argv:pairs()
    else:sparse()
