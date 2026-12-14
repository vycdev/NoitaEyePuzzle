"""Allow all relative delays in the window, retaining actual frame bars."""
from common import core,build,line,pack,run,Random,perf_counter,CAP,eyes,save,FRAMES,Counter,plants
from itertools import product
from functools import lru_cache
from origins import members
from covers import size


def scan(mode,n,f,h,high):
    front,wire=pack(*f)
    start=perf_counter()
    head,raw=run(line([mode,n]+front+[h,high,CAP]+wire),'window')
    limited,nodes,weak,count=map(int,head.split())
    z=set(map(int,raw.split()))
    assert len(z)==count
    stats=dict(limited=bool(limited),nodes=nodes,compressed=weak,count=count,
               sizes=Counter(map(size,z)),seconds=round(perf_counter()-start,6))
    return stats,z


def joint(g,f,starts):
    rows,p=f
    obs=[[(x,r[j-1] if j else p) for j,x in enumerate(r) if x in g] for r in rows]
    end=max(starts)
    @lru_cache(None)
    def walk(t,heads):
        if t==end and all(j==len(r) for j,r in zip(heads,obs)):
            return True
        legal=set(g)
        for i,j in enumerate(heads):
            if starts[i]<=t and j<len(obs[i]):
                legal.intersection_update(obs[i][j])
        for x in legal:
            step=tuple(j+(starts[i]<=t and j<len(obs[i]) and obs[i][j][0]==x)
                       for i,j in enumerate(heads))
            if (t<end or step!=heads) and walk(min(end,t+1),step):
                return True
        return False
    return walk(0,(0,)*len(rows))


def controls():
    rng=Random(734)
    d=Counter()
    for trial in range(24):
        n=3+trial%4
        m=2+trial%3
        h=trial%4
        p=None if trial%3==1 else rng.randrange(n)
        rows=[]
        for i in range(m):
            r=[]
            for _ in range(rng.randrange(9)):
                x=rng.randrange(n)
                if x==(r[-1] if r else p):
                    x=(x+1)%n
                r.append(x)
            rows.append(r)
        f=rows,p
        a,z=scan(0,n,f,h,n)
        b,w=scan(1,n,f,h,n)
        assert not a['limited'] and not b['limited'] and z==w
        for g in range(1,1<<n):
            if size(g)<3:
                continue
            hits={tuple(t) for t in product(range(h+1),repeat=m) if min(t)==0}
            for i in range(m):
                for j in range(i):
                    diffs={a for a in range(-h,h+1)
                           if joint(members(g),([rows[i],rows[j]],p),(max(0,a),max(0,-a)))}
                    hits={t for t in hits if t[i]-t[j] in diffs}
            d['subsets']+=1
            assert bool(hits)==(g in z)
    for fi,b,s,c,off,scatter,groups,src,p in plants(rng):
        starts=[0,8,2,2]+[rng.randrange(9) for i in range(5)]
        rows=[]
        for i,r in enumerate(src):
            draws=[core.draws(s,starts[i]+off*g[0]) for g in groups]
            prev=p
            wire=[]
            for a in r:
                g=groups[a]
                for _ in range(4096):
                    x=g[draws[a](len(g))]
                    if x!=prev:
                        break
                    d['retries']+=1
                else:
                    raise TimeoutError
                wire.append(x)
                prev=x
            rows.append(wire)
        for g in groups:
            assert joint(g,(rows,p),starts)
            d['verified']+=1
        g=next(g for g in groups if len(g)>=3)
        f=([[g.index(x) if x in g else len(g)+j%2 for j,x in enumerate(r)] for r in rows],
           g.index(p) if p in g else None)
        for mode in (0,1):
            t,z=scan(mode,len(g)+2,f,8,len(g))
            assert not t['limited'] and (1<<len(g))-1 in z
        d['FI' if fi else 'EN']+=1
    return d


def main():
    start=perf_counter()
    d=dict(controls=controls())
    print(d,flush=True)
    for c in FRAMES:
        entry=d[str(c)]={}
        for mode in (0,1):
            stats,z=scan(mode,83,core.frame(eyes(),c),8,57)
            entry[str(mode)]=stats
            print(c,mode,stats,flush=True)
            if not mode:
                prior=z
            elif not stats['limited'] and not entry['0']['limited']:
                assert z==prior
            d['seconds']=round(perf_counter()-start,6)
            save('window',d)


if __name__=='__main__':
    build('window')
    main()
