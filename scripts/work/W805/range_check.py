"""Selection at the exposed W1/E2 shift, with independent shorter copy designs."""
from common import *
from time import perf_counter
import placements as P
import shorter
import single
import json

DIAG=1,2,10
BLOCK={(1,k,2,k+10) for k in range(71,79)}
ARMS13=("short","in_range","double","exact","long","none")


def explanations():
    rows=[bytes(x[1:]) for x in I.E]
    table={}
    for m in range(25,49):
        sets=defaultdict(list)
        opts=P.maps(rows,DIAG,m,10,50)
        assert P.options(rows,DIAG,m,10,50)==opts
        marked=set()
        for a,j in sorted(opts):
            b=a+10
            x,y=rows[1][a-1:a-1+m],rows[2][b-1:b-1+m]
            if j<0:
                dist=-1
            else:
                dist=shorter.distance(x,y,j)
                assert dist==shorter.distance(y,x,j)
            if dist>2:
                continue
            marked.add((a,j))
            if a>71 or a+m<=78:
                tag="partial"
            elif j>=0 and 71<=a+j<=78:
                tag="edit"
            else:
                tag="intact"
            sets[tag].append((a,j,dist))
        common=P.direct_intersect(DIAG,marked,m)
        assert (BLOCK<=common)==(28<=m<=33)
        table[m]=dict(sets)
    return table


def matched(lang,law,i):
    rng=stream("range",lang,law,i)
    raw,ks,retries=W.plaintext(rng,lang,"N")
    size=len(W.TEXT[lang][1])
    key=V.make_key(law,size,rng)
    source=rng.randrange(1,3)
    target=3-source
    for m,labels in [(rng.randint(25,27),("short",)),(rng.randint(28,33),("in_range","double","exact")),
                     (44,("long",))]:
        a=rng.randint(50,min(L[1],L[2]-10)-m+1)
        s=a-1+(source-1)*10
        t=a-1+(target-1)*10
        ref=raw[source][s:s+m]
        assert len(ref)==m
        edits=rng.sample(range(10,m-10),2)
        new=[(ref[k]+rng.randint(1,size-1))%size for k in edits]
        for tag in labels:
            tx=raw[:]
            tx[target]=raw[target][:]
            tx[target][t:t+m]=ref
            n=0 if tag=="exact" else (2 if tag=="double" else 1)
            for k,v in zip(edits[:n],new):
                tx[target][t+k]=v
            assert sum(x!=y for x,y in zip(tx[1][a-1:a-1+m],tx[2][a+9:a+9+m]))==n
            yield tag,key,tx,a,m
    yield "none",key,raw,None,None


def evaluate(rows,tx,tag,start,m,counts):
    hits=scan(rows)
    es=choose(rows,hits)[1]
    result=single.rank(rows,es)
    counts["packets"]+=1
    if not result:
        return
    counts["selected"]+=1
    neg,floor,p,a,q,b=result[0]
    if (p,q,b-a)!=DIAG:
        return
    counts["target"]+=1
    end=floor-neg-1
    x,y=tx[p][a-1:a+7],tx[q][b-1:b+7]
    assert len(x)==len(y)==8
    wrong=sum(l!=r for l,r in zip(x,y))
    within=start is not None and start<=a and a+8<=start+m
    counts["target_error"]+=int(wrong>0)
    counts["target_inside"]+=int(within)
    if tag not in ("none","double"):
        assert end>=m
        if floor<=m:
            assert not wrong and within
    if (floor,end)!=(28,33):
        return
    counts["matching"]+=1
    counts["matching_error"]+=int(wrong>0)
    counts["matching_inside"]+=int(within)
    counts["matching_wrong_pairs"]+=wrong
    if a==71:
        counts["same_start"]+=1
        counts["same_start_error"]+=int(wrong>0)
    if counts["matching"]==1:
        labels=single.verify(rows,DIAG)
        assert set.intersection(*(set(labels[t]) for t in range(a,a+8)))==set(range(28,34))


def run(lang,law,deadline):
    start=perf_counter()
    totals={k:Counter() for k in ARMS13}
    for i in range(10000):
        if perf_counter()>=deadline:
            raise TimeoutError
        for tag,key,tx,a,m in matched(lang,law,i):
            rows=encode(law,key,tx,i<25)
            evaluate(rows,tx,tag,a,m,totals[tag])
        if i in (99,2499,4999,7499):
            print(lang,law,i+1,round(perf_counter()-start,1),flush=True)
    elapsed=round(perf_counter()-start,3)
    save("range-"+lang+"-"+law+".json",dict(totals=totals,seconds=elapsed))
    print(lang,law,elapsed,[(k,c["matching"],c["matching_error"]) for k,c in totals.items()],flush=True)


if __name__=="__main__":
    if len(sys.argv)==2 and sys.argv[1]=="eye":
        t0=perf_counter()
        table=explanations()
        save("range-eye.json",dict(options=table,seconds=round(perf_counter()-t0,3)))
        print([(m,{g:len(v) for g,v in values.items()}) for m,values in table.items()])
    else:
        end=perf_counter()+(int(sys.argv[2]) if len(sys.argv)>2 else 950)
        for lang,law in CELLS:
            if len(sys.argv)<2 or lang==sys.argv[1]:
                run(lang,law,end)
