"""Map all seven retained Eye runs under separate, conditional copy premises."""
from common import *
import placements as P
import shorter
from adaptive import gap
from time import perf_counter


def catalog(rows,diag):
    # With m fixed, changing the protected length and first permitted clock
    # only removes options. Check that nesting by independent enumeration.
    p,q,d=diag
    sets={}
    reference=P.maps(rows,diag,25,0,1)
    valid=set()
    for a,j in reference:
        x=rows[p][a-1:a+24]
        y=rows[q][a+d-1:a+d+24]
        if j>=0:
            ok=shorter.distance(x,y,j)<=2
            assert gap(x,y,25,j)==gap(y,x,25,j)==ok
            if not ok:
                continue
        valid.add((a,j))
    for lo in (1,50):
        for pad in (0,10):
            allowed={(a,j) for a,j in reference if min(a,a+d)>=lo and (j<0 or pad<=j<25-pad)}
            assert P.options(rows,diag,25,pad,lo)==allowed
            opts=allowed & valid
            common=P.shared(diag,opts,25)
            assert common==P.direct_intersect(diag,opts,25)
            sets[lo,pad]=opts,{k for _,k,_,_ in common}
    return sets


def control(lang,law):
    start=perf_counter()
    totals=Counter()
    for i in range(25):
        txs,key,plants,*_=sample(lang,law,i,"coverage")
        for arm,tx in zip(ARMS[:2],txs):
            rows=encode(law,key,tx,True)
            for p,a,q,b,n,j in plants:
                diag=p,q,b-a
                cuts=catalog(rows,diag)
                for (lo,pad),(opts,forced) in cuts.items():
                    truth=set(range(a,a+n))
                    if arm=="interrupted":
                        truth.remove(a+j)
                    assert opts and forced<=truth
                    witness=False
                    for k in range(n-24):
                        g=j-k if arm=="interrupted" and k<=j<k+25 else -1
                        if g<0 or pad<=g<25-pad:
                            assert (a+k,g) in opts
                            witness=True
                    assert witness
                    totals[arm+"_checks"]+=1
                    totals[arm+"_forced"]+=len(forced)
        if i==0:
            print(lang,law,"first",round(perf_counter()-start,2),flush=True)
    save("coverage-"+lang+"-"+law+".json",dict(totals=totals,seconds=round(perf_counter()-start,3)))
    print(lang,law,totals,round(perf_counter()-start,2),flush=True)


def observed():
    start=perf_counter()
    rows=[bytes(x[1:]) for x in I.E]
    edges=choose(rows,scan(rows))[1]
    result=[]
    configs={diag:catalog(rows,diag) for diag in P.diags(edges)}
    for p,a,q,b,n in I.runs(edges):
        block=set(range(a,a+n))
        for (lo,pad),(opts,forced) in configs[p,q,b-a].items():
            omit={c for c in block if any(not s<=c<s+25 for s,j in opts)}
            edit={s+j for s,j in opts if j>=0 and s+j in block}
            keep=block&forced
            if opts:
                assert keep==block-omit-edit
            else:
                assert not keep
            record=dict(start=[p,a,q,b],length=n,lo=lo,pad=pad,options=len(opts),
                        omit=sorted(omit),edit=sorted(edit),required=sorted(keep))
            result.append(record)
            print((p,a,q,b,n),lo,pad,len(opts),sorted(keep),flush=True)
    save("coverage-eye.json",dict(runs=result,seconds=round(perf_counter()-start,3)))


if __name__=="__main__":
    if len(sys.argv)==2 and sys.argv[1]=="eye":
        observed()
    else:
        for lang,law in CELLS:
            if len(sys.argv)<2 or lang==sys.argv[1]:
                control(lang,law)
