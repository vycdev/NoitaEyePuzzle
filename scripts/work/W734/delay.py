"""Check the nine distinct delays 0..8 on otherwise arbitrary proposal tapes."""
from common import (core,eyes,save,FRAMES,perf_counter,Random,pack,line,
                    build,run,CAP,combinations,Counter,plants)
from origins import members
from itertools import permutations
from functools import lru_cache


def scan(mode,n,f,high,limit=CAP):
    front,wire=pack(*f)
    start=perf_counter()
    raw=run(line([mode,n]+front+[high,limit]+wire),'delay')
    limited,nodes,weak,count=map(int,raw[0].split())
    z={}
    for s in raw[1:]:
        g,*adj=map(int,s.split())
        z[g]=tuple(adj)
    assert len(z)==count
    stats=dict(limited=bool(limited),nodes=nodes,weak=weak,exact_pairs=count,
               sizes=Counter(len(members(g)) for g in z),seconds=round(perf_counter()-start,6))
    return stats,z


def joint(g,f,order):
    # Independent recursive prefix-language intersection. One panel
    # launches per step. Only after the last launch can a no-op be elided.
    rows,p=f
    obs=[[(x,rows[i][j-1] if j else p) for j,x in enumerate(rows[i]) if x in g]
         for i in order]
    m=len(order)
    @lru_cache(None)
    def walk(t,heads):
        if t>=m-1 and all(j==len(r) for j,r in zip(heads,obs)):
            return True
        allowed=set(g)
        for i,j in enumerate(heads):
            if i<=t and j<len(obs[i]):
                allowed.intersection_update(obs[i][j])
        for x in allowed:
            step=tuple(j+(i<=t and j<len(obs[i]) and obs[i][j][0]==x)
                       for i,j in enumerate(heads))
            if (t<m-1 or step!=heads) and walk(min(m-1,t+1),step):
                return True
        return False
    return walk(0,(0,)*m)


def path(a,order):
    return all(a[i]>>j&1 for i,j in zip(order,order[1:]))


def controls():
    d=Counter()
    rng=Random(734)
    for trial in range(54):
        n=2+trial%5
        m=2+trial%4
        p=rng.choice([None,rng.randrange(n)])
        rows=[]
        for _ in range(m):
            r=[]
            for _ in range(rng.randrange(9)):
                x=rng.randrange(n)
                if x==(r[-1] if r else p):
                    x=(x+1)%n
                r.append(x)
            rows.append(r)
        f=rows,p
        a,z=scan(0,n,f,n)
        b,w=scan(1,n,f,n)
        assert not a['limited'] and not b['limited'] and z==w
        for g in range(1,1<<n):
            v=members(g)
            edges=tuple(sum(1<<j for j in range(m) if i!=j and joint(v,f,[i,j]))
                        for i in range(m))
            possible=any(path(edges,o) for o in permutations(range(m)))
            assert possible==(g in z)
            if possible:
                assert edges==z[g]
            d['subsets']+=1
            if m<=4:
                for o in permutations(range(m)):
                    valid=joint(v,f,o)
                    ok=path(edges,o)
                    assert not valid or ok
                    d['full_orders']+=1
                    d['path_only']+=ok and not valid
    for fi,b,s,c,off,scatter,groups,src,p in plants(rng):
        order=list(range(9))
        rng.shuffle(order)
        lines=[]
        for i,r in enumerate(src):
            draws=[core.draws(s,order.index(i)+(g[0] if off else 0)) for g in groups]
            prev=p
            wire=[]
            for a in r:
                g=groups[a]
                for _ in range(4096):
                    x=g[draws[a](len(g))]
                    if x!=prev:
                        break
                    d['frame' if not wire else 'retry']+=1
                else:
                    raise TimeoutError
                wire.append(x)
                prev=x
            lines.append(wire)
        for g in groups:
            assert joint(g,(lines,p),order)
            d['groups']+=1
        # Probe one real group after mapping the complement to alternating
        # dummy labels to avoid inventing a repeated wire card.
        g=groups[0]
        rows=[[g.index(x) if x in g else len(g)+j%2 for j,x in enumerate(r)] for r in lines]
        bar=g.index(p) if p in g else None
        for mode in (0,1):
            t,z=scan(mode,len(g)+2,(rows,bar),len(g))
            assert not t['limited'] and path(z[(1<<len(g))-1],order)
        d['FI' if fi else 'EN']+=1
    assert d['path_only'] and d['frame']
    return d


def main():
    start=perf_counter()
    d=dict(controls=controls())
    print(d,flush=True)
    for c in FRAMES:
        entry=d[str(c)]={}
        f=core.frame(eyes(),c)
        for mode in (0,1):
            stats,z=scan(mode,83,f,57)
            print(c,mode,stats,flush=True)
            entry[str(mode)]=stats
            save('delay',d)
            if not mode:
                prior=z
            elif not stats['limited'] and not entry['0']['limited']:
                assert z==prior
                for o in (list(range(9)),list(range(8,-1,-1))):
                    sizes=Counter(len(members(g)) for g,a in z.items() if path(a,o))
                    entry['order_'+str(o[0])]=sizes
                    print(c,o[0],sizes,flush=True)
        d['seconds']=round(perf_counter()-start,6)
        save('delay',d)


if __name__=='__main__':
    build('delay')
    main()
