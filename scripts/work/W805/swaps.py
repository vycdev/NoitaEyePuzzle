"""Necessary two-swap compatibility of proposed copy interruptions."""
from common import *
import placements as P
import matching as M
import global_check as G
import gaps
from time import perf_counter


def catalog(rows,m,pad,eye=False):
    data=defaultdict(set)
    counts=Counter()
    for p,q in M.PAIRS:
        for d in range(m+49-L[p],L[q]-m-48):
            if not d:
                continue
            if not eye and not M.dll.marks(rows[p],rows[q],L[p],L[q],d,m,pad,50,None,None):
                continue
            diag=p,q,d
            opts=P.maps(rows,diag,m,pad,50)
            if eye:
                assert opts==P.options(rows,diag,m,pad,50)
            for a,j in sorted(opts):
                b=a+d
                x,y=rows[p][a-1:a-1+m],rows[q][b-1:b-1+m]
                if j<0:
                    counts["continuous"]+=1
                else:
                    before=dict(zip(x[:j],y[:j]))
                    after=dict(zip(x[j+1:],y[j+1:]))
                    hole=x[j],y[j]
                    dist=gaps.distance(gaps.allowed(before,after,hole,83))
                    assert dist==gaps.exhaustive(before,after,hole,83)
                    counts["distance_"+str(dist)]+=1
                    if dist==3:
                        continue
                data[diag].add((a,j))
    return data,counts


def check(rows,m,pad,plants,arm):
    data,counts=catalog(rows,m,pad,arm=="eye")
    flags={(p,q):1 for p,q,d in data}
    n,forced,possible=G.pairing(flags)
    original={ (p,q,b-a):(a,l,j) for p,a,q,b,l,j in plants }
    if plants:
        assert n>0
        for diag,(a,l,j) in original.items():
            assert diag in data
            # A change in the first or last ten need not fit the ten-protected
            # premise. Synthetic checks use pad=0.
            for s in range(l-m+1):
                k=j-s if arm=="interrupted" and s<=j<s+m else -1
                assert (a+s,k) in data[diag]
    hits=scan(rows)
    base,_=choose(rows,hits)
    glob=set()
    unique=[]
    for p,q in sorted(forced):
        choices=[d for u,v,d in data if (u,v)==(p,q)]
        if len(choices)==1:
            diag=p,q,choices[0]
            unique.append(diag)
            glob.update(P.shared(diag,data[diag],m))
    edges=long_edges(base&glob)
    if plants:
        assert edges<=I.expand(w[:5] for w in plants)
        if arm=="interrupted":
            assert not edges & {(p,a+j,q,b+j) for p,a,q,b,l,j in plants}
    return dict(m=m,pad=pad,matchings=n,forced=sorted(forced),unique=unique,pairs=sorted(flags),
                candidates=[[p,q,d,sorted(opts)] for (p,q,d),opts in sorted(data.items())] if not plants else [],
                runs=list(I.runs(edges)),counts=counts)


if __name__=="__main__":
    start=perf_counter()
    tiny=gaps.tiny()
    results={}
    for lang,law in CELLS:
        counts=defaultdict(Counter)
        for i in range(25):
            texts,key,plants=G.sample_var(lang,law,i,"swaps")
            for tx,arm in zip(texts,ARMS[:2]):
                rows=encode(law,key,tx,True)
                for m in (34,35,36):
                    r=check(rows,m,0,plants,arm)
                    counts[arm+str(m)].update(r["counts"])
                    counts[arm+str(m)].update(packets=1,matchings=r["matchings"],nonempty=int(bool(r["runs"])))
        results[lang+"-"+law]=counts
        print(lang,law,round(perf_counter()-start,2),flush=True)
    rows=[bytes(r[1:]) for r in I.E]
    eyes=[check(rows,m,pad,[],"eye") for m in (34,35,36) for pad in (0,10)]
    for r in eyes:
        print({k:v for k,v in r.items() if k!="candidates"})
    save("swaps.json",dict(tiny=tiny,controls=results,eyes=eyes,seconds=round(perf_counter()-start,3)))
