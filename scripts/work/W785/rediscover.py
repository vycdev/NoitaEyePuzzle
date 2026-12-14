"""Restoration cost threshold, with each packet supplying its own hit coordinates."""
from collections import Counter
from ctypes import CDLL, POINTER, c_int
from itertools import combinations
import json
from time import perf_counter

from inputs import CELLS,E,L,OUT,TMP,W,expand,runs,save
from surgery import components
from extend import implied
from selection import split
from endpoints import local


def conditions(edges,rows,positive=False):
    # Every unequal partner of a repeated label (in either direction)
    # gives a closed interval. Consecutive occurrences suffice, verified
    # here against the minimal intervals among all mismatching pairs.
    needs=[]
    for p,a,q,b,n in runs(edges):
        xs=rows[p][a:a+n]
        ys=rows[q][b:b+n]
        if W.iso(xs,ys):
            continue
        assert not positive
        last=[{},{}]
        recent=[]
        for i,(x,y) in enumerate(zip(xs,ys)):
            for seen,u,v in [(last[0],x,y),(last[1],y,x)]:
                if u in seen and seen[u][1]!=v:
                    recent.append((seen[u][0],i))
                seen[u]=i,v
        all_bad=[(i,j) for i,j in combinations(range(n),2) if (xs[i]==xs[j])!=(ys[i]==ys[j])]
        assert all(any(i<=l and r<=j for l,r in recent) for i,j in all_bad)
        for i,j in recent:
            if not any(l>=i and r<=j and (l,r)!=(i,j) for l,r in recent):
                needs.append(tuple((p,a+t,q,b+t) for t in range(i,j+1)))
    return sorted(needs,key=len)


native=CDLL(str(TMP/"paths.dylib")).threshold
native.argtypes=[c_int,c_int,POINTER(c_int),c_int,POINTER(c_int),c_int]
native.restype=c_int


def packet(edges,lab,needs):
    blocks={lab[e[:2]] for span in needs for e in span}
    names={u:i for i,u in enumerate(sorted(set().union(*blocks)))}
    links=[names[v] for e in sorted(edges) if e[:2] in names for v in (e[:2],e[2:])]
    readings=[]
    for span in needs:
        readings.append(len(span))
        readings.extend(names[v] for e in span for v in (e[:2],e[2:]))
    return (len(names),len(links)//2,(c_int*len(links))(*links),len(needs),
            (c_int*len(readings))(*readings))


def test(rows,hits,tx,timing,info):
    edges=expand([h[:5] for h in hits])
    if tx:
        true={e for e in edges if tx[e[0]][e[1]-1]==tx[e[2]][e[3]-1]}
        assert not conditions(implied(components(true)),rows,positive=True)
    lower=sum(local(rows[p][a:a+n],rows[q][b:b+n]) for p,a,q,b,n in runs(edges))
    if lower>=4:
        info["direct"]+=1
        return True
    lab=components(edges)
    needs=conditions(implied(lab),rows)
    if not needs:
        return False
    info["max_vertices"]=max(info["max_vertices"],max(map(len,lab.values())))
    args=packet(edges,lab,needs)
    start=perf_counter()
    first=native(*args,0)
    middle=perf_counter()
    second=native(*args,1)
    timing[0]+=middle-start
    timing[1]+=perf_counter()-middle
    assert first==second
    if not first:
        info["extra"]+=1
    return not first


def main():
    start=perf_counter()
    timing=[110.,110.]
    data={}
    for cell in CELLS:
        g=json.loads((TMP/(cell+".json")).read_text())
        data[cell]={}
        with (TMP/(cell+".bin")).open("rb") as f:
            for tag in ("ref","check"):
                info=Counter()
                for obs,hits,_ in g[tag]:
                    rows=[[None]+list(r) for r in split(f.read(sum(L)))]
                    tx=split(f.read(sum(L))) if cell!="N3" else None
                    if max(timing)>300:
                        info["unknown"]+=1
                        continue
                    ge=test(rows,hits,tx,timing,info)
                    info.update(dict(n=1,ge4=int(ge),joint=int(ge and all(a>=b for a,b in zip(obs,[12,3,4])))))
                    if tx:
                        info["positive"]+=1
                if not info["unknown"]:
                    info["upper"]=(1+info["ge4"])/(1+info["n"])
                data[cell][tag]=dict(info)
        print(cell,data[cell]["ref"],timing,flush=True)
    hits=json.loads((OUT/"decision.json").read_text())["eye"]["hits"]
    obs=Counter()
    assert test(E,hits,None,timing,obs)
    save("rediscover.json",dict(cells=data,eye=dict(obs),timing=timing,seconds=perf_counter()-start))
    print("seconds",perf_counter()-start)


if __name__=="__main__":
    main()
