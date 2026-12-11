"""Finite two-site envelope and paired power on reassigned backgrounds."""
import csv
import json
import random
from collections import Counter
from functools import lru_cache
from time import perf_counter
from screen import E, OUT, SPLITS, PROBES, common, read, fixture
from replay import reconstruct
from blocks import calc, indicator

M=SPLITS.index(E)
DOSES=(2,4,8,16,32)


def patterns(n=9,limit=5,x=(0,)):
    if len(x)==n:
        yield x
    else:
        for i in range(min(limit,max(x)+2)):
            yield from patterns(n,limit,x+(i,))


def canonical(x):
    labels={}
    return tuple(labels.setdefault(v,len(labels)) for v in x)


def slow(x,s):
    a=Counter(x[i] for i in s)
    b=Counter(x[i] for i in range(9) if i not in s)
    total=0
    for i,v in enumerate(x):
        own,opp=(a,b) if i in s else (b,a)
        own[v]-=1
        if not (own&opp):
            total+=int(own[v]>0)-int(opp[v]>0)
        own[v]+=1
    return total


@lru_cache(None)
def vector(x):
    scores=tuple(sum(indicator(x,s)[0]) for s in SPLITS)
    assert scores==tuple(slow(x,s) for s in SPLITS)
    return scores


def rank(values,i):
    v=values[i]
    return sum(t>=v for t in values)


def replay(cells,i,h):
    totals=[]
    for s in SPLITS:
        west=set(range(9))-set(s)
        score=0
        for p,x in cells.items():
            for j in range(9):
                own,opp=(s,west) if j in s else (west,s)
                a={x[k] for k in own if k!=j}
                b={x[k] for k in opp}
                if not a&b:
                    score+=(x[j] in a)-(x[j] in b)
        totals.append(score)
    s=SPLITS[i]
    valid=True
    for p in PROBES:
        x=cells[p]
        a={x[j] for j in s if j!=h}
        b={x[j] for j in range(9) if j not in s}
        valid &= not a&b and x[h] in a
    return totals,valid


def envelope(cells,base):
    viable=[]
    possibilities=Counter()
    for x in patterns():
        calls,clean=indicator(x,E)
        possibilities[sum(calls)]+=1
        if clean and calls[8]==1:
            viable.append(x)
    rest=[sum(v) for v in zip(*(base[p] for p in cells if p not in PROBES))]
    hist=Counter()
    witness={}
    for i,x in enumerate(viable):
        partial=[a+b for a,b in zip(rest,vector(x))]
        for y in viable[i:]:
            totals=[a+b for a,b in zip(partial,vector(y))]
            r=rank(totals,M)
            hist[r]+=1
            witness.setdefault(r,(x,y,totals))
    evidence={}
    for r in {min(hist),max(hist)}:
        x,y,totals=witness[r]
        test=common(reconstruct())
        test.update(dict(zip(PROBES,[x,y])))
        assert replay(test,M,8)==(totals,True)
        evidence[r]=dict(x=x,y=y,score=totals[M])
    # Each replacement changes the physical-minus-rival margin from a
    # known difference to at most max(cell)-min(cell). Relax joint feasibility.
    cap=max(possibilities)-min(possibilities)
    guaranteed=[]
    for k in range(32):
        ahead=1
        for j in range(len(SPLITS)):
            if j==M:
                continue
            gains=sorted((cap+u[j]-u[M] for p,u in base.items() if p not in PROBES),reverse=True)
            ahead+=rest[j]-rest[M]>=2*cap+sum(gains[:k])
        guaranteed.append(ahead)
        if ahead<=6:
            break
    return dict(possibilities=dict(possibilities),viable=len(viable),pairs=sum(hist.values()),
                ranks=dict(sorted(hist.items())),examples=evidence,margin_cap=cap,
                relaxed_rank_floor_by_extra_sites=guaranteed)


def simulate(cells,base):
    rng=random.Random(45403)
    scores=[sum(v) for v in zip(*base.values())]
    counts=Counter()
    rates=Counter()
    background=[p for p in cells if p not in PROBES]
    for i,s in enumerate(SPLITS):
        for rep in range(32):
            h,copy=rng.sample(s,2)
            loc=list(PROBES)+rng.sample(background,30)
            totals=[scores.copy(),scores.copy()]
            plants=[{},{}]
            for k,p in enumerate(loc,1):
                bits=[rng.getrandbits(1) for _ in range(9)]
                if k<=2:
                    bits[h]=bits[copy]
                for arm in (0,1):
                    x=tuple(v+2*arm*(j not in s) for j,v in enumerate(bits))
                    plants[arm][p]=x
                    values=vector(canonical(x))
                    totals[arm]=[a+b-c for a,b,c in zip(totals[arm],values,base[p])]
                    if k not in DOSES:
                        continue
                    good=all(indicator(plants[arm][q],s)[0][h]==1 for q in PROBES)
                    if arm:
                        assert good
                    # A clean probe with 5 East, 4 West, and only two
                    # possible values per side always supplies both hits.
                    r=rank(totals[arm],i)
                    if (i,rep) in [(0,0),(125,31)]:
                        test=common(reconstruct())
                        test.update(plants[arm])
                        assert replay(test,i,h)==(totals[arm],good)
                    counts[k,arm,r]+=1
                    rates[k,arm,'rank']+=r<=6
                    rates[k,arm,'full']+=r<=6 and good
    with (OUT/'power_ranks.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['dose','separate','rank','count'])
        for key in sorted(counts):
            w.writerow([*key,counts[key]])
    return {k:{name:{key:rates[k,arm,key] for key in ['rank','full']}
               for arm,name in enumerate(['shared','separate'])} for k in DOSES}


if __name__=='__main__':
    start=perf_counter()
    cells=common(read())
    base={p:vector(canonical(x)) for p,x in cells.items()}
    out={'envelope':envelope(cells,base)}
    print(out,flush=True)
    out['n']=126*32
    out['injection']=simulate(cells,base)
    ctrl=common(fixture(read(),False))
    data=[calc(ctrl,s) for s in SPLITS]
    ranks={k:[rank([d[k] for d in data],i) for i in range(126)] for k in ('peak','pair','triple')}
    out['shared_any']=sum(any(ranks[k][i]<=2 and data[i][k]>0 for k in ranks) for i in range(126))
    out['vectors']=vector.cache_info().currsize
    out['elapsed']=perf_counter()-start
    print(out)
    (OUT/'power.json').write_text(json.dumps(out,indent=2)+'\n')
