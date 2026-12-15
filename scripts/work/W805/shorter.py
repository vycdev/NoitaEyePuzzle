"""Exact matching frontier under the necessary single-change NC test."""
from common import *
import placements as P
import matching as M
import global_check as G
import gaps
from time import perf_counter
from functools import lru_cache


@lru_cache(maxsize=50000)
def distance(x,y,j):
    f=dict(zip(x[:j],y[:j]))
    g=dict(zip(x[j+1:],y[j+1:]))
    hole=x[j],y[j]
    dist=gaps.distance(gaps.allowed(f,g,hole,83))
    assert dist==gaps.exhaustive(f,g,hole,83)
    return dist


def candidates(rows,p,q,m,pad,lo,deadline):
    for d in range(m+lo-1-L[p],L[q]-m-lo+2):
        if perf_counter()>=deadline:
            raise TimeoutError
        if not d:
            continue
        if not M.dll.marks(rows[p],rows[q],L[p],L[q],d,m,pad,lo,None,None):
            continue
        diag=p,q,d
        options=P.maps(rows,diag,m,pad,lo)
        assert options==P.options(rows,diag,m,pad,lo)
        for a,j in sorted(options):
            b=a+d
            k=distance(rows[p][a-1:a-1+m],rows[q][b-1:b-1+m],j) if j>=0 else -1
            if k<=2:
                yield d,a,j,k


def frontier(rows,base,m,pad,lo,deadline):
    choices={}
    trials={}
    for p,q in M.PAIRS:
        it=candidates(rows,p,q,m,pad,lo,deadline)
        first=next(it,None)
        if first:
            choices[p,q]=first
            trials[p,q]=it
    count,forced,possible=G.pairing(choices)
    valid=[set(s) for s in M.ALL if set(s)<=choices.keys()]
    assert len(valid)==count and (not count or forced==set.intersection(*valid))
    unique=[]
    keep=set()
    for p,q in sorted(forced):
        opts=[choices[p,q]]
        for x in trials[p,q]:
            opts.append(x)
            if x[0]!=opts[0][0]:
                break
        if opts[-1][0]==opts[0][0]:
            d=opts[0][0]
            unique.append((p,q,d))
            need={(a,j) for _,a,j,_ in opts}
            keep.update(P.direct_intersect((p,q,d),need,m))
    records=[[p,q,*v] for (p,q),v in choices.items()]
    return dict(m=m,n=count,edges=records,mandatory=sorted(forced),unique=unique,
                sample=sorted(valid[0]) if valid else [],runs=list(I.runs(long_edges(keep&base))))


def main():
    start=perf_counter()
    r=[bytes(row[1:]) for row in I.E]
    base=choose(r,scan(r))[0]
    table=[]
    try:
        for lo,maxm in [(50,36),(1,39)]:
            for pad in (0,10):
                prev=set()
                group=[]
                for m in range(maxm,24,-1):
                    t=frontier(r,base,m,pad,lo,start+900)
                    now={tuple(e[:2]) for e in t["edges"]}
                    assert prev<=now
                    prev=now
                    group.append(t)
                    print(lo,pad,m,t["n"],t["mandatory"],t["runs"],round(perf_counter()-start,1),flush=True)
                    if t["n"] and not t["mandatory"]:
                        break
                table.append(dict(lo=lo,pad=pad,group=group))
    except TimeoutError:
        table.append(dict(lo=lo,pad=pad,group=group,unknown_from=m))
    save("shorter.json",dict(cells=table,distance_calls=distance.cache_info()._asdict(),
                             seconds=round(perf_counter()-start,3)))


if __name__=="__main__":
    main()
