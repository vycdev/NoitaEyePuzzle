"""Finite truth, cap boundaries and interleaved positive controls."""
from common import (Counter,Random,core,build,plants,partitions,encode,request,run,
                    census,save,parse,perf_counter,combinations,product)


def probes(n,framed,s,pools,budget=4096):
    lines=run(request(4,n,framed,s,groups=pools,budget=budget))
    assert len(lines)==len(pools)
    return {g:tuple(map(int,x.split())) for g,x in zip(pools,lines)}


def brute(g,rows,p):
    # A shortest witness has no wholly wasted proposals. Enumerate all
    # tapes of length at most the number of observable acceptances.
    wire=[[(x,r[j-1] if j else p) for j,x in enumerate(r) if x in g] for r in rows]
    for tape in product(g,repeat=sum(map(len,wire))):
        for obs in wire:
            cursor=0
            for z in tape:
                if cursor==len(obs):
                    break
                x,b=obs[cursor]
                if z!=b:
                    if z!=x:
                        break
                    cursor+=1
            if cursor!=len(obs):
                break
        else:
            return True
    return False


def tiny(rng):
    stats=Counter()
    ev=Counter()
    for n in range(2,8):
        pools=[g for k in range(1,n+1) for g in combinations(range(n),k)]
        parts=list(partitions(n))
        assert len(parts)==[0,1,2,5,15,52,203,877][n]
        for case in range(40):
            s=rng.randrange(1,core.P)
            p=None if case%2==0 else rng.randrange(n)
            off=(case//2)%2
            m=n-1 if case%3==0 else n
            rows=[[rng.randrange(m) for _ in range(rng.randrange(3 if case<12 else 10))]
                  for _ in range(3)]
            if case>=20:
                parts0=rng.choice(parts)
                src=[]
                for i in range(3):
                    a=[]
                    for _ in range(7):
                        allowed=[j for j,g in enumerate(parts0) if len(g)>1 or
                                 (a[-1]!=j if a else g[0]!=p)]
                        if allowed:
                            a.append(rng.choice(allowed))
                    src.append(a)
                rows=encode(parts0,s,off,src,p,ev)
                if case>=36:
                    rows[0][0]=(rows[0][0]+1)%n
                    stats['mutations']+=1
            framed=(rows,p)
            batch=''.join(request(mode,n,framed,s,groups=pools) for mode in (0,1,4))
            raw=run(batch)
            a,b=[parse(raw[i:i+4],n,sum(map(len,rows)),True) for i in (0,4)]
            checks={g:tuple(map(int,x.split())) for g,x in zip(pools,raw[8:])}
            for flag,field in [(0,'free'),(1,'reset'),(4,'offset')]:
                truth=Counter(str(len(g)) for g,t in checks.items() if
                              (t[flag]==-1 if flag else t[0]))
                assert truth==(a[field]['passes'] if flag else a[field])
                assert a[field]==b[field]
            if case<12:
                for g,t in checks.items():
                    assert brute(g,rows,p)==bool(t[0])
                    stats['brute_tape_subsets']+=1
            stats['packets']+=1
            stats['subsets']+=len(pools)
            for offset in (0,1):
                hit=set()
                for groups in parts:
                    ids={x:i for i,g in enumerate(groups) for x in g}
                    src=[[ids[x] for x in r] for r in rows]
                    good=encode(groups,s,offset,src,p,ev)==rows
                    assert good==all(checks[g][1+offset*3]==-1 for g in groups)
                    stats['partitions']+=1
                    if good:
                        hit.add(len(groups))
                stats['yes']+=len(hit)
                stats['no']+=n-len(hit)
                legal=[g for g in pools if checks[g][1+offset*3]==-1]
                bound=core.certificate(n,legal)
                assert all(k>=bound['minimum_by_savings'] for k in hit)
                assert not(hit and bound['uncovered'])
    assert ev['blocked'] and ev['at_frame'] and ev['at_repeat']
    return dict(counts=stats,draws=ev)


def full(rng):
    stats=Counter()
    for fi,b,s,c,off,scatter,groups,src,p in plants(rng):
        rows=encode(groups,s,off,src,p,stats)
        packet=[[b[74+i],66,5][:c]+[b[x] for x in r] for i,r in enumerate(rows)]
        assert core.to_slots(core.frame(packet,c),b)==(rows,p)
        tests=probes(83,(rows,p),s,groups)
        assert all(t[0] and t[1+off*3]==-1 for t in tests.values())
        stats['sensitive']+=any(t[4-off*3]!=-1 for t in tests.values())
        stats['unseen']+=83-len({x for r in rows for x in r})
        stats['FI' if fi else 'EN']+=1
        stats['groups']+=len(groups)
        stats['panels']+=9
        stats['characters']+=sum(map(len,rows))
        if not scatter:
            check=probes(83,(rows,p),s,list(core.intervals(83)))
            legal=[g for g,t in check.items() if t[1+off*3]==-1]
            assert core.boundaries(83,legal)>>len(groups)&1
            assert core.reverse_check(83,legal)(83,len(groups))
            stats['interval_packets']+=1
        decoys=set(groups)
        for _ in range(512):
            decoys.add(tuple(sorted(rng.sample(range(83),rng.randrange(1,5)))))
        tests=probes(83,(rows,p),s,list(decoys))
        legal=[g for g,t in tests.items() if t[1+off*3]==-1]
        assert core.cover(83,legal,len(groups))[0] is True
        assert core.cover(83,legal,len(groups),cap=1)==(None,1)
        stats['extra_subsets']+=len(decoys)-len(groups)
    assert stats['rejected'] and stats['sensitive'] and stats['unseen']
    return stats


def edge():
    # A common tape 0,0,1,0 makes the 3rd separated visits disagree.
    g=(0,1)
    f=([[0,1,2,0],[0,2,0,2,1],[],[2,0]],None)
    assert probes(4,f,core.S,[g])[g][0] and brute(g,*f)
    assert not probes(4,([[0,2,1],[0,2,0,2,1]],None),core.S,[g])[g][0]
    assert probes(4,([[1],[2,0,1]],0),core.S,[g])[g][0]
    assert probes(4,([[0],[2,0,1]],0),core.S,[g])[g][0]==0
    assert probes(4,([[0,2,0]],None),core.S,[(0,)])[(0,)][1]==-1
    assert probes(4,([[0,0]],None),core.S,[(0,)])[(0,)][1]==1
    assert probes(4,f,core.S,[(3,)])[(3,)][1]==-1
    for mode in (0,1):
        assert census(mode,4,f,core.S,cap=1)['capped']
    # Find a genuine long rejection streak for the two-card sampler.
    s=core.S
    prior=-1
    seen=0
    for i in range(2_000_000):
        u=s*core.G%core.P
        b=int(u>core.P//2)
        if b!=prior:
            if seen>=16:
                break
            before,prior,seen=s,b,0
        seen+=1
        s=u
    else:
        raise AssertionError
    f=([[1-prior]],prior)
    a=probes(2,f,before,[g],seen+1)[g]
    assert a[:4]==(1,-1,seen,seen+1)
    assert probes(2,f,before,[g],seen)[g][1]==-2
    # Long explicit common tape, with all rejections in one panel and
    # none in another. Proposals 1..4095 are all zero.
    longrows=[[1],[2,0]*4095+[1]]
    assert probes(3,(longrows,0),core.S,[g])[g][0]
    return dict(state=before,bar=prior,rejections=seen,artificial_rejections=4095)


if __name__=='__main__':
    build('check')
    rng=Random(734)
    start=perf_counter()
    d=dict(edge=edge(),tiny=tiny(rng),full=full(rng))
    d['seconds']=round(perf_counter()-start,6)
    print(d)
    save('controls',d)
