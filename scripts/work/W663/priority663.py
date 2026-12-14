"""Minimize total first offsets with independent two-ended best-first enumeration."""
import heapq, sys
from collections import defaultdict
from functools import lru_cache
from itertools import product
from trial663 import Counter, detail, inputs, gaps, math, time, save, OUT, json, old
from population663 import count
from tops663 import complete, distances
from power663 import short_law, oracle, bin_tail


def search(s,limit=150000,ignore=frozenset()):
    m=len(s)-1
    edges=Counter(zip(s,s[1:]))
    targets=[e for e,n in edges.items() if n>1 and e not in ignore]
    bit={e:1<<i for i,e in enumerate(targets)}
    full=(1<<len(bit))-1
    codes={}
    adj=[defaultdict(list),defaultdict(list)]
    arcs=[defaultdict(list),defaultdict(list)]
    k=0
    for (u,v),n in edges.items():
        b=((1<<n)-1)<<k
        k+=n
        codes[u,v]=b
        adj[0][u].append(v)
        adj[1][v].append(u)
        arcs[0][u].append((v,b,bit.get((u,v),0)))
        arcs[1][v].append((u,b,bit.get((u,v),0)))
    dist=[[distances(adj[1-side],e[side]) for e in targets] for side in range(2)]

    @lru_cache(None)
    def lower(side,u,mask):
        if not mask:return 0
        # The next first visit after d arcs costs d to every waiting mark,
        # plus one to every mark other than the one just reached.
        n=bin(mask).count('1')
        best=m*m+1
        left=mask
        while left:
            mark=left&-left
            left-=mark
            i=mark.bit_length()-1
            d=dist[side][i].get(u)
            if d is not None:
                best=min(best,n*(d+1)-1+lower(side,targets[i][1-side],mask^mark))
        return best

    first=(0,0,0,0,s[0],s[-1],full,full,(1<<m)-1)
    queue=[first]
    ways={first:1}
    states=1
    best=len(bit)*(m-1)-gaps(s)+sum(pos[-1]-pos[0] for u,v,pos in detail(s) if (u,v) in ignore)
    mass=0
    terminals=0
    while queue:
        state=heapq.heappop(queue)
        bound,d,cost,nl,a,b,L,R,live=state
        if bound>best:break
        mult=ways.pop(state)
        if not L and not R:
            terminals+=1
            left=Counter({e:bin(bits&live).count('1') for e,bits in codes.items() if bits&live})
            n=complete(left,a,b,count)
            if n:
                assert not mass or cost==best
                best=cost
                mass+=n*mult
            continue
        # Side choice depends only on the current state. Each full trail
        # induces exactly one sequence of partial scans.
        side=int(not L or (R and nl>d-nl))
        index=(d-nl if side else nl)
        for v,bits,t in arcs[side][b if side else a]:
            choices=bits&live
            if not choices:continue
            rem=live^(choices&-choices)
            u1,u2=(a,v) if side else (v,b)
            l,r=L,R
            g=cost
            if t:
                if (R if side else L)&t:
                    g+=index
                    if side:r^=t
                    else:l^=t
                # Last copy removed without scanning the far side's first.
                if not bits&rem and (l|r)&t:
                    g+=m-1-index
                    l&=~t
                    r&=~t
            newl=nl+1-side
            f=(g+newl*bin(l).count('1')+(d+1-newl)*bin(r).count('1')
               +lower(0,u1,l)+lower(1,u2,r))
            if f>best:continue
            ns=(max(f,bound),d+1,g,newl,u1,u2,l,r,rem)
            if ns in ways:
                ways[ns]+=mult
            else:
                if states==limit:
                    lower.cache_clear()
                    return None,None,states
                heapq.heappush(queue,ns)
                ways[ns]=mult
                states+=1
    lower.cache_clear()
    assert mass and terminals
    return len(bit)*(m-1)-best,mass,states


def verify(draw):
    n=controls=0
    for s in product(range(3),repeat=9):
        if not all(a!=b for a,b in zip(s,s[1:])) or not detail(s):continue
        h=Counter(map(gaps,old.exact(s)))
        assert search(s)[:2]==(max(h),h[max(h)])
        n+=1
    ref=json.loads((OUT/'tops.json').read_text())
    for arm,source in [('pos','base'),('neg','neg'),('eye','eye')]:
        for i,row in enumerate(ref[arm] if arm!='eye' else [ref['eye']]):
            seq=draw(source,i) if arm!='eye' else inputs()[0]
            for t in row['rows']:
                s=seq[t['index']]
                assert search(s)[:2]==(t['top'],t['mass'])
                controls+=1
    return dict(tiny=n,controls=controls)


def shard(j):
    import resource
    resource.setrlimit(resource.RLIMIT_CPU,(1000,1000))
    start=time.monotonic()
    t0=time.process_time()
    _,draw,_=inputs()
    checks=verify(draw) if j==0 else {}
    print(checks,flush=True)
    stats=defaultdict(Counter)
    unresolved=[]
    for i in range(j,19999,2):
        seq=draw('incidence',i)
        active=[s for s in seq if detail(s)]
        k=sum(len(v)-1 for s in active for _,_,v in detail(s))
        row=stats[k]
        row['n']+=1
        num=den=1
        for s in active:
            if len(s)<=46:
                h=short_law(s)
                num*=h[max(h)]
                den*=sum(h.values())
            else:
                top,mass,n=search(s)
                row['states']+=n
                row['max_states']=max(row['max_states'],n)
                if mass is None:
                    unresolved.append(i)
                    row['cap']+=1
                    num=0
                    break
                assert top>=gaps(s)
                num*=mass
                den*=count(s)
        assert 0<=num<=den
        row['constant']+=num==den
        row['exact']+=20*num<=den
        row['power']+=oracle(num/den)
        if (i//2+1)%1000==0:
            print(i,len(unresolved),time.process_time()-t0,flush=True)
    result=dict(stats=stats,unresolved=unresolved,checks=checks,cpu=time.process_time()-t0,
                seconds=time.monotonic()-start)
    save('priority'+str(j),result)
    print(result,flush=True)


def combine():
    rows=defaultdict(Counter)
    for j in range(2):
        raw=json.loads((OUT/f'priority{j}.json').read_text())
        for k,r in raw['stats'].items():rows[k].update(r)
    old=json.loads((OUT/'population.json').read_text())
    n=sum(r['n'] for r in rows.values())
    assert n==19999 and all(v['n']==old['rows'][k]['n'] for k,v in rows.items())
    width=sum(v['cap'] for v in rows.values())/n
    avg=sum(v['power'] for v in rows.values())/n
    assert avg-width<=old['mean']+1e-10
    upper=avg+math.sqrt(math.log(100)/(2*n))
    result=dict(low=avg-width,high=avg,upper=upper,tail=bin_tail(upper),
                exact=sum(v['exact'] for v in rows.values())/n,states=sum(r['states'] for r in rows.values()))
    save('priority',result)
    print(result)


if __name__=='__main__':
    if len(sys.argv)==1:combine()
    else:shard(int(sys.argv[1]))
