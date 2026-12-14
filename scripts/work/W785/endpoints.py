"""Audit the meaning of the scanner's boundaries on simulated text."""
from collections import Counter, defaultdict
from itertools import groupby
import json
from time import perf_counter
from inputs import CELLS,E,L,OUT,TMP,save
from selection import split


def local(x,y):
    # All prior cells mapping to different partners give closed intervals.
    # Choose the earliest unmet right endpoint, which hits its interval and
    # never does worse than any earlier choice inside it.
    cost=0
    f,g={},{}
    for a,b in zip(x,y):
        if (a in f and f[a]!=b) or (b in g and g[b]!=a):
            cost+=1
            f.clear()
            g.clear()
        else:
            f[a]=b
            g[b]=a
    # Independent DP. Every conflict interval identified by comparing
    # position pairs must contain a deletion. Maintain every possible
    # last deletion and the cheapest prefix ending at it.
    if len(set(x))==len(set(y))==len(set(zip(x,y))):
        assert cost==0
        return 0
    state={-1:0}
    for j in range(len(x)):
        prev=max((i for i in range(j) if (x[i]==x[j])!=(y[i]==y[j])),default=-1)
        tmp={s:v for s,v in state.items() if s>=prev}
        tmp[j]=min(state.values())+1
        state=tmp
    assert min(state.values())==cost
    return cost


def detail(hits,tx,bag,outer):
    for p,a,q,b,n,reps in hits:
        a-=1
        b-=1
        x,y=tx[p],tx[q]
        okay=[x[a+i]==y[b+i] for i in range(n)]
        left=okay[0] and (a==0 or b==0 or x[a-1]!=y[b-1])
        right=okay[-1] and (a+n==len(x) or b+n==len(y) or x[a+n]!=y[b+n])
        longest=max((sum(group) for good,group in groupby(okay) if good),default=0)
        outer[n-longest]+=1
        bag.update(dict(hits=1,full=all(okay),left=left,right=right,
                        both_ends=left and right,whole_exact_run=left and right and all(okay),
                        no_matching_letter=not any(okay)))


def merge(hits,rows,tx,bag,trim):
    intervals=defaultdict(list)
    for p,a,q,b,n,r in hits:
        spans=intervals[p,q,b-a]
        start,end=a-1+trim,a-1+n-trim
        if spans and start<=spans[-1][1]:
            assert start>=spans[-1][0] and end>=spans[-1][1]
            spans[-1][1]=end
        else:
            spans.append([start,end])
    diagonals=cost=cells=wrong=0
    for (p,q,d),spans in intervals.items():
        total=0
        for a,b in spans:
            cells+=b-a
            changes=local(rows[p][a:b],rows[q][a+d:b+d])
            total+=changes
            if tx:
                misses=sum(u!=v for u,v in zip(tx[p][a:b],tx[q][a+d:b+d]))
                assert changes<=misses
                wrong+=misses
        diagonals+=total>0
        cost+=total
    bag.update(dict(packets=1,nonempty=bool(cells),cells=cells))
    if tx:
        bag.update(dict(wrong=wrong,clean=bool(cells) and not wrong))
    return diagonals,cost


def one(rows,hits,tx,group):
    detail(hits,tx,group["ends"],group["outer"]) if tx else None
    return sum((merge(hits,rows,tx,group[str(t)],t) for t in (0,4)),())


def blank():
    return dict(ends=Counter(),outer=Counter(),**{"0":Counter(),"4":Counter()})


def analyze(cell,eye):
    g=json.loads((TMP/(cell+".json")).read_text())
    width=sum(L)
    table={}
    with (TMP/(cell+".bin")).open("rb") as f:
        for tag in ("ref","check"):
            panel=blank()
            dist=[Counter() for _ in eye]
            for s,hits,ks in g[tag]:
                rows=split(f.read(width))
                tx=split(f.read(width)) if cell!="N3" else None
                values=one(rows,hits,tx,panel)
                for c,v in zip(dist,values):
                    c[v]+=1
            panel["hist"]=dist
            counts=[sum(n for v,n in c.items() if v>=b) for b,c in zip(eye,dist)]
            panel["upper"]=counts
            panel["bonf"]=[min(1,4*(n+1)/(len(g[tag])+1)) for n in counts]
            table[tag]=panel
        assert not f.read(1)
    return table


if __name__=="__main__":
    start=perf_counter()
    hits=json.loads((OUT/"decision.json").read_text())["eye"]["hits"]
    group=blank()
    eye=one([bytes(r[1:]) for r in E],hits,None,group)
    print(eye,group,flush=True)
    results={}
    for c in CELLS:
        results[c]=analyze(c,eye)
        r=results[c]["ref"]
        print(c,r["ends"],r["0"],r["4"],r["upper"],flush=True)
    save("endpoints.json",dict(eye=eye,raw=group["0"],trim=group["4"],cells=results,
                               seconds=perf_counter()-start))
    print("seconds",perf_counter()-start)
