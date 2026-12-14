"""Panel-dependent PM restart or carry. Exact endpoint tests by segmentation."""
from common import (core,pack,line,build,run,Random,perf_counter,CAP,combinations,Counter,
                    plants,save,eyes,FRAMES,comb)
from origins import members
import sys


def query(mode,n,f,s,types,lo,hi,limit=CAP,delays=None):
    front,wire=pack(*f)
    if delays is not None:
        mode+=2
        wire=list(delays)+wire
    return line([mode,n]+front+[s,types,lo,hi,limit]+wire)


def parse(raw):
    masks=set()
    stats=dict(nodes=0,largest=0,longest=0,caps=[])
    for row in raw:
        k,limited,calls,draws,*ids=map(int,row.split())
        stats['nodes']+=calls
        stats['largest']=max(stats['largest'],calls)
        stats['longest']=max(stats['longest'],draws)
        if limited:
            stats['caps'].append(k)
        else:
            assert all(len(members(g))==k for g in ids)
            masks.update(ids)
    return stats,masks


def offsets(g,types):
    return {extra+delay for extra in range(types) for delay in (0,g[0])}


def direct(g,f,s,types,delays=None,fixed=None):
    rows,p=f
    projected=[[(x,r[j-1] if j else p) for j,x in enumerate(r) if x in g] for r in rows]
    def segment(trace,off):
        draw=core.draws(s,off)
        for events in trace:
            for x,b in events:
                if x==b:
                    return False
                for _ in range(4096):
                    y=g[draw(len(g))]
                    if y!=b:
                        break
                else:
                    raise TimeoutError
                if x!=y:
                    return False
        return True
    starts=sorted(offsets(g,types)) if fixed is None else [fixed]
    if delays is None:
        delays=[0]*len(rows)
    # A reset schedule partitions a packet into independently seeded segments.
    reach=[True]+[False]*len(rows)
    reset=True
    for j in range(1,len(rows)+1):
        fresh=any(segment(projected[j-1:j],off+delays[j-1]) for off in starts)
        reset &= fresh
        reach[j]=fresh and reach[j-1] or any(
            reach[i] and any(segment(projected[i:j],off+delays[i]) for off in starts)
            for i in range(j-2,-1,-1))
    continuous=[off for off in starts if segment(projected,off+delays[0])]
    assert reach[-1] or not (reset or continuous)
    return reach[-1],reset,continuous


def small(rng,card):
    cases=[]
    data=Counter()
    for i in range(120):
        n=rng.randrange(2,9)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(0,9))]
              for j in range(rng.randrange(1,6))]
        f=(rows,rng.choice([None,rng.randrange(n)]))
        s=rng.randrange(1,core.P)
        types=1+i%2
        headers=[rng.randrange(83) for _ in rows] if card else None
        truth={core.mask(g) for k in range(2,n+1) for g in combinations(range(n),k)
               if direct(g,f,s,types,headers)[0]}
        cases.append((n,f,s,types,truth,headers))
        data['subsets']+=2**n-n-1
        data['packets']+=1
        data['yes']+=len(truth)
    inputs=''.join(query(mode,n,f,s,t,2,n,delays=h) for n,f,s,t,_,h in cases for mode in (0,1))
    raw=iter(run(inputs,'carry'))
    for n,f,s,t,truth,h in cases:
        for mode in (0,1):
            stats,got=parse([next(raw) for _ in range(n-1)])
            assert not stats['caps'] and truth<=got
            if f[1] is None:
                assert truth==got
            if not mode:
                first=got
            else:
                assert first==got
        data['extras']+=len(got-truth)
    for mode in (0,1):
        stats,_=parse(run(query(mode,5,([[0,1,2]],1),core.S,2,2,4,1),'carry'))
        assert stats['caps']
    return data


def positive(rng,card):
    d=Counter()
    for fi,b,seed,c,off,scatter,groups,src,p in plants(rng):
        types=1 if seed==core.decks()[9][1] else 2
        if types==2:
            seed=core.decks()[82][1]
        states=[None]*len(groups)
        rows=[]
        headers=b[74:] if card else None
        for j,r in enumerate(src):
            for i,g in enumerate(groups):
                if states[i] is None or rng.randrange(2):
                    states[i]=core.draws(seed,rng.choice(sorted(offsets(g,types)))+(headers[j] if card else 0))
                    d['resets']+=1
                else:
                    d['carry']+=1
            prev=p
            wire=[]
            for a in r:
                g=groups[a]
                for _ in range(4096):
                    x=g[states[a](len(g))]
                    if x!=prev:
                        break
                    d['retries']+=1
                else:
                    raise TimeoutError
                wire.append(x)
                prev=x
            rows.append(wire)
        f=(rows,p)
        for g in groups:
            possible,reset,cont=direct(g,f,seed,types,headers)
            assert possible
            d['requires_carry']+=not reset
            d['requires_mixed']+=not reset and not cont
        for mode in (0,1):
            stats,got=parse(run(query(mode,83,f,seed,types,2,4,delays=headers),'carry'))
            assert not stats['caps'] and {core.mask(g) for g in groups}<=got
            if not mode:
                prior=got
            else:
                assert prior==got
        d['groups']+=len(groups)
        d['FI' if fi else 'EN']+=1
    assert d['requires_mixed'] and d['retries']
    return d


def main(card):
    file='card' if card else 'carry'
    start=perf_counter()
    rng=Random(734)
    d=dict(tiny=small(rng,card),plants=positive(rng,card))
    d['controls_seconds']=round(perf_counter()-start,6)
    print(d,flush=True)
    save(file,d)
    rows=eyes()
    for c in FRAMES:
        budget=[CAP,CAP]
        for stop in (9,82):
            entry=d[f'c{c}_{stop}']={}
            b,s=core.decks()[stop]
            f=core.to_slots(core.frame(rows,c),b)
            types=1 if stop==9 else 2
            headers=tuple(r[0] for r in rows) if card else None
            if card:
                assert headers==b[74:]
            scans=[]
            for mode in (0,1):
                t=perf_counter()
                stats,got=parse(run(query(mode,83,f,s,types,2,57,budget[mode],headers),'carry'))
                stats['seconds']=round(perf_counter()-t,6)
                budget[mode]-=stats['nodes']
                print(c,stop,mode,stats,flush=True)
                entry['raw' if mode else 'index']=stats
                scans.append(got)
                save(file,d)
            pairs=set()
            continuous=Counter()
            reset=0
            fixed=Counter()
            for g in combinations(range(83),2):
                valid,fresh,ongoing=direct(g,f,s,types,headers)
                if valid:
                    pairs.add(core.mask(g))
                reset+=fresh
                for extra in range(types):
                    for delay in (0,1):
                        code=f'{stop+extra}_{delay}'
                        off=extra+delay*g[0]
                        continuous[code]+=off in ongoing
                        if card:
                            fixed[code]+=int(fresh and direct(g,f,s,types,headers,off)[1])
            if card:
                entry['fixed_resets']=fixed
            entry.update(pairs=len(pairs),reset_only=reset,continuous=continuous)
            if all(not entry[key]['caps'] for key in ('raw','index')):
                assert scans[0]==scans[1]
                upper=scans[0]
                exact=[members(v) for v in upper if direct(members(v),f,s,types,headers)[0]]
                assert pairs=={core.mask(g) for g in exact if len(g)==2}
                entry.update(relaxed=len(upper),exact=Counter(map(len,exact)),
                             excess=sum(len(g)-2 for g in exact),
                             subset_mass=sum(comb(83,k) for k in range(2,58)))
            print(entry,flush=True)
            d['seconds']=round(perf_counter()-start,6)
            save(file,d)


if __name__=='__main__':
    build('carry')
    main("--card" in sys.argv)
