"""Panel-wide resets, every set partition, no selected keys stored."""
from common import (core,eyes,save,FRAMES,perf_counter,Random,partitions,pack,line,
                    build,run,CAP,combinations,Counter,request,encode,plants)
from origins import members
from covers import price,size
from threshold import construct


def mask(pair):
    i,j=sorted(pair)
    return 1<<(j*(j-1)//2+i)


def splits(m,lo,hi):
    return {sum(mask(pair) for b in a for pair in combinations(b,2)):a
            for a in partitions(m) if lo<=len(a)<=hi}


def scan(n,f,lo,hi,high,key=0,detail=True,limit=CAP):
    front,wire=pack(*f)
    raw=run(line([n]+front+[lo,hi,high,limit,key,int(detail)]+wire),'global')
    cut,nodes,count=map(int,raw[0].split())
    assert len(raw)==count+1
    out={}
    for s in raw[1:]:
        k,*m=map(int,s.split())
        out[k]=set(m) if detail else m
    return dict(capped=bool(cut),nodes=nodes),out


def verify_split(f,part,chosen,n=83):
    rows,p=f
    pools=list(map(members,chosen))
    checks=''.join(request(4,n,([rows[i] for i in b],p),core.S,groups=pools) for b in part)
    raw=run(checks)
    return [all(s[0]=='1' for s in raw[i::len(pools)]) for i in range(len(pools))]


def controls():
    rng=Random(734)
    d=Counter()
    for trial in range(32):
        m=2+trial%4
        n=rng.randrange(3,8)
        p=None if trial%3 else rng.randrange(n)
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
        candidates=list(range(1,1<<n))
        stats,z=scan(n,f,1,m,n)
        a=splits(m,1,m)
        assert not stats['capped'] and set(z)==set(a)
        for k,part in a.items():
            direct=verify_split(f,part,candidates,n)
            assert z[k]=={g for g,v in zip(candidates,direct) if v}
            d['comparisons']+=len(direct)
            d['splits']+=1
    for fi,b,s,c,off,scatter,groups,src,p in plants(rng):
        origins=[s,rng.randrange(1,core.P),rng.randrange(1,core.P)]
        part=[(0,3,6),(1,4,7),(2,5,8)]
        full=[encode(groups,t,off,src,p,d) for t in origins]
        rows=[full[i%3][i] for i in range(9)]
        assert all(verify_split((rows,p),part,list(map(core.mask,groups))))
        d['planted']+=len(groups)
        d['FI' if fi else 'EN']+=1
    return d


def survey():
    start=perf_counter()
    d=dict(controls=controls())
    print(d,flush=True)
    f=core.frame(eyes(),3)
    for lo,hi,h in [(3,5,57),(6,7,4)]:
        t=perf_counter()
        stats,counts=scan(83,f,lo,hi,h,detail=False)
        parts=splits(9,lo,hi)
        assert set(parts)==set(counts)
        entry=dict(stats=stats,seconds=round(perf_counter()-t,6))
        for depth in range(lo,hi+1):
            values=[counts[k] for k,a in parts.items() if len(a)==depth]
            mx=max(i for v in values for i,x in enumerate(v[2:],1) if x)
            entry[str(depth)]=dict(total=len(values),maximum_size=mx,
                maximum_candidates=max(sum(v[3:]) for v in values),
                maximum_nonsingleton_support=max(v[0] for v in values),
                maximum_larger_support=max(v[1] for v in values),
                maximum_triples=max(v[4] for v in values))
        d[str(hi)]=entry
        print(entry,flush=True)
        save('shared_survey',d)
    d['seconds']=round(perf_counter()-start,6)
    save('shared_survey',d)


if __name__=='__main__':
    build('global')
    survey()
