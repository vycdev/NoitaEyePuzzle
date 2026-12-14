"""Free multi-origin feasibility. Keep masks in memory for certificate checks only."""
from common import (core,build,pack,line,run,request,CAP,perf_counter,save,eyes,Random,
                    Counter,combinations,plants,partitions,encode,FRAMES)
from validate import probes


def scan(mode,n,f,d,high,cap=CAP,emit=True):
    front,wire=pack(*f)
    start=perf_counter()
    raw=run(line([mode,n]+front+[d,high,cap,int(emit)]+wire),'origins')
    tag,cut,nodes=raw[-3].split()
    assert tag=='end'
    def matrix(row):
        return {f'{i//d+1},{i%d+1}':int(v) for i,v in enumerate(row.split()) if v!='0'}
    r=dict(capped=bool(int(cut)),nodes=int(nodes),chains=matrix(raw[-2]),eligible=matrix(raw[-1]))
    legal={int(a):int(b) for a,b in (s.split() for s in raw[:-3])}
    if emit:
        assert len(legal)==sum(r['eligible'].values())
    r['seconds']=round(perf_counter()-start,6)
    return r,legal


from functools import lru_cache


@lru_cache(maxsize=200000)
def members(g):
    return tuple(i for i in range(g.bit_length()) if g>>i&1)


def tiny(rng):
    stats=Counter()
    for trial in range(72):
        n=2+trial%6
        m=2+(trial//6)%5
        p=None if trial%3==0 else rng.randrange(n)
        rows=[]
        for _ in range(m):
            r=[]
            for _ in range(rng.randrange(9)):
                x=rng.randrange(n)
                if x==(r[-1] if r else p) and trial%7:
                    x=(x+1)%n
                r.append(x)
            rows.append(r)
        pools=[g for k in range(1,n+1) for g in combinations(range(n),k)]
        tests=''.join(request(4,n,([rows[i] for i in subset],p),core.S,groups=pools)
                      for k in range(1,m+1) for subset in combinations(range(m),k))
        output=iter(run(tests))
        allowed={s:[int(next(output)[0]) for _ in pools]
                 for k in range(1,m+1) for s in combinations(range(m),k)}
        truth={}
        for assignment in sorted(partitions(m),key=len):
            for i,g in enumerate(pools):
                if all(allowed[s][i] for s in assignment):
                    truth.setdefault(core.mask(g),len(assignment))
                stats['panel_partitions']+=1
        for d in {1,2,m}:
            for mode in (0,1):
                r,z=scan(mode,n,(rows,p),d,n)
                assert not r['capped'] and z=={g:k for g,k in truth.items() if k<=d}
                stats['subsets']+=len(pools)
        stats['cases']+=1
    return stats


def mixed(rng):
    stats=Counter()
    for fi,b,s,c,off,scatter,groups,src,p in plants(rng):
        d=2+stats['packets']%3
        seeds=[s]+[rng.randrange(1,core.P) for _ in range(d-1)]
        choices=[[rng.randrange(d) for _ in src] for _ in groups]
        # Independent streams permit combining panels at the same event:
        # only consecutive visits to this pool can cause a rejection.
        variants=[encode(groups,u,off,src,p,stats) for u in seeds]
        rows=[[variants[choices[a][i]][i][j] for j,a in enumerate(r)] for i,r in enumerate(src)]
        for a,g in enumerate(groups):
            sub=[[rows[i] for i in range(9) if choices[a][i]==q] for q in range(d)]
            for block in sub:
                if block:
                    assert probes(83,(block,p),s,[g])[g][0]
                    stats['blocks']+=1
            small=[[g.index(x) if x in g else len(g) for x in r] for r in rows]
            bar=g.index(p) if p in g else None
            for mode in (0,1):
                r,z=scan(mode,len(g)+1,(small,bar),d,len(g))
                assert z[core.mask(range(len(g)))]<=d and not r['capped']
            stats['needs_multiple']+=z[core.mask(range(len(g)))]>1
            stats['groups']+=1
        stats['FI' if fi else 'EN']+=1
        stats['packets']+=1
    return stats


def validate():
    rng=Random(734)
    start=perf_counter()
    d=dict(tiny=tiny(rng),plants=mixed(rng))
    d['seconds']=round(perf_counter()-start,6)
    save('origin_controls',d)
    print(d,flush=True)


def both(f,d,high):
    results=[]
    legal=[]
    for mode in (0,1):
        info,z=scan(mode,83,f,d,high)
        results.append(info)
        legal.append(z)
        print(d,high,mode,info,flush=True)
    if not any(r['capped'] for r in results):
        assert legal[0]==legal[1] and results[0]['chains']==results[1]['chains']
        return results,legal[0]
    return results,None


def first():
    rows=eyes()
    data={}
    for c in FRAMES:
        f=core.frame(rows,c)
        for d,high in [(1,83),(4,57)]:
            data[f'c{c}_d{d}'],_=both(f,d,high)
            save('origins',data)


if __name__=='__main__':
    build('origins')
    validate()
    first()
