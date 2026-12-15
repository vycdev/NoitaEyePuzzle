"""Timing constraints on an existing projection. No candidate retained."""
from projection import *
from collections import defaultdict

def project(seq,t0,end):
    return seq[t0:end]

def outline(t0,tr):
    # All starts from a through end-1 are known, even if a<t0.
    fixed=sorted(set(tr))
    assert fixed[0]<=t0
    return fixed[0],t0+len(tr),fixed

def bits(seq):
    return tuple(int(i==s) for i,s in enumerate(seq))

def fill(starts,h):
    return [s for s,e in zip(starts,starts[1:]+[h]) for _ in range(e-s)]

def valid(start_bits,edges):
    h=len(start_bits)
    if not start_bits[0]:return False
    s=0
    for t,b in enumerate(start_bits[1:],1):
        if b:
            if t not in edges[s]:return False
            s=t
    return h in edges[s]

def periodic(p,t0,tr,edges):
    a,end,K=outline(t0,tr)
    h=len(edges)-1
    ones={s%p for s in K}|{0}
    zero={s%p for s in range(a,end) if s not in K}
    if ones&zero:return 0,None
    ways=[0]*(p+1)
    ways[0]=1
    prev={}
    for s in range(p):
        if not ways[s]:continue
        for e in edges[s]:
            if e>p:continue
            if e%p in zero or any(s<x<e for x in ones):continue
            if all(min(h,e+k) in edges[s+k] for k in range(p,h-s,p)):
                ways[e]+=ways[s]
                prev[e]=s
    if not ways[p]:return 0,None
    k=p
    chosen=[]
    while k:
        k=prev[k]
        chosen.append(k)
    seq=fill([i for i in range(h) if i%p in chosen],h)
    return ways[p],seq

def direct_period(p,t0,tr,edges,maximum):
    # Start at the first forced block. Extend the fixed run up to the
    # next copy of this block. Only the unknown end of this period branches.
    a,end,K=outline(t0,tr)
    h=len(edges)-1
    word=tuple(int(i in K) for i in range(a,end))
    def test(seq):
        return valid([seq[(i-a)%p] for i in range(h)],edges)
    if len(word)>=p:
        return int(word[:-p]==word[p:] and test(word[:p]))
    if a%p and p-a%p<len(word) and not word[p-a%p]:return 0
    def rec(seq,last):
        if len(seq)==p:return int(test(seq))
        j=len(seq)
        if j-last>maximum:return 0
        # The first full period starts at a, with a matching cut at a+p.
        n=rec(seq+(1,),j) if j-last>=2 else 0
        if (j+a)%p and j-last<maximum:n+=rec(seq+(0,),last)
        return n
    return rec(word,K[-1]-a)

def bitcount(x):return bin(x).count('1')

def mask(steps):
    return sum(1<<j for j in set(steps))

def minimum_period(t0,seen,edges,hi):
    h=len(edges)-1
    for p in range(2,h):
        total=used=0
        first=None
        for tr in seen:
            n,ans=periodic(p,t0,tr,edges)
            assert n==direct_period(p,t0,tr,edges,hi)
            if not n:continue
            assert ans[t0:t0+len(tr)]==tr or tuple(ans[t0:t0+len(tr)])==tr
            assert bits(ans)[:-p]==bits(ans)[p:] and valid(bits(ans),edges)
            first=first or ans
            total+=n
            used+=1
        if total:return dict(period=p,ways=total,projections=used),first
    return None,None

def minimum_menu(t0,seen,edges,hi):
    h=len(edges)-1
    # Prefix/suffix tables of undominated sets of complete block lengths.
    def prune(pool):
        ans=[]
        for m in sorted(pool,key=bitcount):
            if not any((k&m)==k for k in ans):ans.append(m)
        return ans
    pre=[set() for _ in edges];pre[0].add(0)
    post=[set() for _ in edges];post[h].add(0)
    for s in range(t0):
        for e in edges[s]:
            if e<=t0:pre[e].update(m|1<<(e-s) for m in prune(pre[s]))
    end=t0+len(next(iter(seen)))
    for s in range(h-1,end-1,-1):
        for e in edges[s]:
            ls=[e-s] if e<h else range(max(2,e-s),hi+1)
            post[s].update(m|1<<d for m in post[e] for d in ls)
        post[s]=prune(post[s])
    best=hi+1
    menus=set()
    rows=[]
    for tr in seen:
        a,end,K=outline(t0,tr)
        required=mask(y-x for x,y in zip(K,K[1:]))
        b=K[-1]
        rows.append((a,b,required,K))
        if bitcount(required)>best:continue
        L=prune([m|required for m in pre[a]])
        R=prune([m|required|1<<d for e in edges[b] if e>=end for m in post[e]
                 for d in ([e-b] if e<h else range(max(2,e-b),hi+1))])
        for x,y in it.product(L,R):
            n=bitcount(x|y)
            if n<best:
                best=n;menus.clear()
            if n==best:menus.add(x|y)
    # Independent exact test of all length menus up to this minimum,
    # counting each (menu, clipped path) once.
    candidates=set()
    for required in set(r[2] for r in rows):
        extra=[i for i in range(2,hi+1) if not required>>i&1]
        for k in range(best+1-bitcount(required)):
            candidates.update(required|mask(xx) for xx in it.combinations(extra,k))
    confirmed=set()
    total=0
    first=None
    for m in candidates:
        @functools.lru_cache(None)
        def walk(s,goal):
            if s==goal:return 1,[]
            ways=0
            witness=None
            for e in edges[s]:
                if e>goal:continue
                if not (m>>(e-s) if e==h else (m>>(e-s))&1):continue
                v,tail=walk(e,goal)
                if v:
                    ways+=v
                    witness=[s]+tail
            return ways,witness
        for a,b,required,K in rows:
            if required&m!=required:continue
            count,prefix=walk(0,a)
            if not count:continue
            for e in edges[b]:
                if e<end or not (m>>(e-b) if e==h else (m>>(e-b))&1):continue
                n,suffix=walk(e,h)
                if n:
                    assert bitcount(m)==best
                    confirmed.add(m)
                    total+=count*n
                    if first is None:first=fill(prefix+K+suffix,h)
    assert confirmed==menus and first and valid(bits(first),edges)
    return dict(minimum=best,menus=len(menus),menu_paths=total),first

def tiny():
    r=rng('rhythm')
    cases=0
    for h in range(5,15):
        for hi in [3,5,7]:
            for _ in range(10):
                edges=[[] for _ in range(h+1)]
                for s in range(h):
                    for e in range(s+1,min(h,s+hi)+1):
                        if (e==h or e-s>=2) and (e==h or r.random()<.85):edges[s].append(e)
                def paths(s):
                    if s==h:yield []
                    else:
                        for e in edges[s]:
                            for tail in paths(e):yield [s]+tail
                all_paths=[fill(a,h) for a in paths(0)]
                if not all_paths:continue
                t0=r.randrange(h//2)
                end=r.randrange(h//2,h+1)
                seen={tuple(a[t0:end]) for a in r.sample(all_paths,min(3,len(all_paths)))}
                legal=[a for a in all_paths if tuple(a[t0:end]) in seen]
                expected=Counter()
                periods=Counter()
                for seq in legal:
                    ls=list(Counter(seq).values())
                    for m in {mask(ls[:-1]+[d]) for d in range(max(ls[-1],2),hi+1)}:
                        expected[m]+=1
                    for p in range(2,h):
                        if bits(seq)[p:]==bits(seq)[:-p]:periods[p]+=1
                P,_=minimum_period(t0,seen,edges,hi)
                assert (P is None)==(not periods)
                if P:assert P['period']==min(periods) and P['ways']==periods[min(periods)]
                M,_=minimum_menu(t0,seen,edges,hi)
                n=min(map(bitcount,expected))
                assert M['minimum']==n and M['menu_paths']==sum(v for m,v in expected.items() if bitcount(m)==n)
                cases+=1
    return cases

if __name__=='__main__':
    tic=time.process_time()
    checks=tiny()
    results=[]
    for tag,rows,decks,cell,seen in passing():
        stop,frame,inv=cell
        g=body(rows,frame)
        _,_,edges=seam(g,bar(decks[stop],frame),masks(stop,inv,max(map(len,g))))
        P,p=minimum_period(33-frame,seen,edges,16)
        M,m=minimum_menu(33-frame,seen,edges,16)
        for tr in (p,m):
            if tr:
                d=replay(rows,decks,cell,tr)
                assert d['bars']==d['failed']==0
        print(tag,P,M,flush=True)
        results.append(dict(tag=tag,cell=cell,period=P,menu=M))
    dump('rhythm.json',dict(tiny=checks,results=results,cpu=time.process_time()-tic))
