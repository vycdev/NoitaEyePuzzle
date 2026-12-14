"""Accumulate excess upper bounds over normalized common delays."""
from window import scan,joint
from common import core,build,line,pack,run,Random,perf_counter,CAP,eyes,save,FRAMES,Counter,MASK
from itertools import product
from origins import members
from covers import size


def census(mode,n,f,h,distinct,z,detail=False):
    front,wire=pack(*f)
    start=perf_counter()
    task=line([mode,n]+front+[h,distinct,len(z),int(detail)]+wire)
    task+=''.join(line([g&MASK,g>>64]) for g in sorted(z))
    head,raw,tail=run(task,'phase')
    nodes,sets,checksum=map(int,head.split())
    bins=list(map(int,raw.split()))
    data=iter(map(int,tail.split()))
    high={k:next(data) for k in data}
    stats=dict(schedule_nodes=nodes,pool_schedules=sets,checksum=checksum,
               above=sum(bins[9:]),bins={i:v for i,v in enumerate(bins) if i and v},
               seconds=round(perf_counter()-start,6))
    assert sum(bins)==(h+1)**len(f[0])
    return stats,high


def validate():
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
        _,z=scan(0,n,f,h,n)
        distinct=1+trial%m
        truth=Counter()
        for g in range(1,1<<n):
            if size(g)<3:
                continue
            hits={tuple(t) for t in product(range(h+1),repeat=m)
                  if min(t)==0 and len(set(t))>=distinct}
            for i in range(m):
                for j in range(i):
                    diffs={a for a in range(-h,h+1)
                           if joint(members(g),([rows[i],rows[j]],p),(max(0,a),max(0,-a)))}
                    hits={t for t in hits if t[i]-t[j] in diffs}
            for t in hits:
                truth[sum(a*(h+1)**i for i,a in enumerate(t))]+=size(g)-2
            d['subsets']+=1
        for mode in (0,1):
            stats,got=census(mode,n,f,h,distinct,z,True)
            assert truth==got
        d['schedules']+=(h+1)**m
    return d


def main():
    start=perf_counter()
    d=dict(controls=validate())
    print(d,flush=True)
    for c in FRAMES:
        entry=d[str(c)]={}
        f=core.frame(eyes(),c)
        a,z=scan(0,83,f,8,57)
        assert not a['limited']
        for mode in (0,1):
            stats,high=census(mode,83,f,8,6,z)
            print(c,mode,stats,flush=True)
            entry[str(mode)]=stats
            if mode:
                assert prior==high
                for field in ('pool_schedules','checksum','above','bins'):
                    assert entry['0'][field]==stats[field]
            else:
                prior=high
            d['seconds']=round(perf_counter()-start,6)
            save('phase',d)


if __name__=='__main__':
    build('phase')
    main()
