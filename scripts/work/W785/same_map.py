"""One fixed bijection across omissions, compared with restarting the map."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
from time import perf_counter

from triangles import MASKS,MENU,precheck
from inputs import CELLS,E,L,OUT,TMP,W,expand,rng_for,runs,save
from experiment import sample,scan,metrics
from endpoints import local
from replay import check_one
from selection import split


def maximum(weights):
    # Add a source vertex at a time, keeping best total by set of
    # matched target vertices. Work separately on disjoint components.
    xy=defaultdict(set)
    yx=defaultdict(set)
    for x,y in weights:
        xy[x].add(y)
        yx[y].add(x)
    left=set(xy)
    best=0
    while left:
        todo={left.pop()}
        group=set()
        while todo:
            x=todo.pop()
            group.add(x)
            left.discard(x)
            for y in xy[x]:
                todo.update(yx[y]-group)
        if len(group)==1:
            best+=max(weights[x,y] for y in xy[x])
            continue
        scores={0:0}
        for x in group:
            saved=scores.copy()
            for y in xy[x]:
                bit=1<<y
                for mask,w in saved.items():
                    if not bit&mask:
                        nxt=bit|mask
                        scores[nxt]=max(scores.get(nxt,0),w+weights[x,y])
        best+=max(scores.values())
    return best


def remove(weights):
    # Distinct arrows are incompatible if just one endpoint is equal.
    # An optimum can always retain all duplicates of a retained arrow.
    edges=list(weights)
    clauses=[(a,b) for a,b in combinations(edges,2) if a[0]==b[0] or a[1]==b[1]]
    @lru_cache(maxsize=None)
    def visit(remaining):
        if not remaining:
            return 0
        return min(weights[e]+visit(tuple(k for k in remaining if e not in clauses[k]))
                   for e in clauses[remaining[0]])
    return visit(tuple(range(len(clauses))))


def statistic(rows,hits,verbose=False):
    totals=defaultdict(int)
    desc=[]
    for p,a,q,b,n in runs(expand([hit[:5] for hit in hits])):
        x,y=rows[p][a:a+n],rows[q][b:b+n]
        if W.iso(x,y):
            continue
        count=Counter(zip(x,y))
        same=n-maximum(count)
        assert same==remove(count)
        dynamic=local(x,y)
        assert same>=dynamic
        totals[p,q,b-a]+=same-dynamic
        if verbose:
            desc.append([p,a,q,b,n,dynamic,same])
    return (sum(v>0 for v in totals.values()),sum(totals.values())),desc


def new(cell,part,n):
    rng=rng_for("single",cell,part)
    source,law,lang=cell.split("-")
    variants=[tag for tag in MASKS if tag[0]==source]
    for i in range(n):
        tag=rng.choice(variants)
        for k in range(500):
            rows,tx,ks,fails=sample(f"{tag}-{law}-{lang}",rng,i<50 and part=="ref")
            if all(tx[p][a-1]!=tx[q][b-1] for p,a,q,b in MASKS[tag]):
                break
        else:
            raise RuntimeError("exhausted")
        hits=scan(rows)
        obs=metrics(hits)
        assert check_one(b"".join(map(bytes,rows)),[list(obs),list(map(list,hits))])==obs
        yield [bytes([255])+bytes(r) for r in rows],hits,obs


def prior(cell):
    g=json.loads((TMP/(cell+".json")).read_text())
    with (TMP/(cell+".bin")).open("rb") as f:
        for part in ("ref","check"):
            for vals,hits,ks in g[part]:
                rows=[bytes([255])+r for r in split(f.read(sum(L)))]
                if cell!="N3":
                    f.read(sum(L))
                yield rows,hits,vals
        assert not f.read(1)


def distribution(cell):
    recorded=prior(cell) if cell in CELLS else None
    d={}
    for part,n in [("ref",2000),("check",300)]:
        data=new(cell,part,n) if recorded is None else (next(recorded) for i in range(n))
        hist=Counter()
        for rows,hits,obs in data:
            pair,_=statistic(rows,hits)
            hist[(*obs,*pair)]+=1
        assert sum(hist.values())==n
        d[part]=hist
    return d


def compare(d,obs):
    ref=d["ref"]
    def tails(x):
        return [sum(n for v,n in ref.items() if v[j]>=x[j]) for j in (3,4)]
    def test(x):
        return min(1,2*(min(tails(x))+1)/2001)
    joint=sum(n for v,n in ref.items() if all(y>=x for x,y in zip(obs,v)))
    own=sum(n for v,n in d["check"].items() if test(v)<=.01)
    hist=Counter()
    for v,n in ref.items():
        hist[v[3:]]+=n
    return dict(upper=tails(obs),adjusted=test(obs),own=own,passes=own<=6,joint=joint,
                hist=[[*k,v] for k,v in sorted(hist.items())])


if __name__=="__main__":
    start=perf_counter()
    precheck()
    data={}
    for cell in MENU+["N3"]:
        data[cell]=distribution(cell)
        print(cell,round(perf_counter()-start,2),flush=True)
    eye=json.loads((OUT/"decision.json").read_text())["eye"]
    v,desc=statistic(E,eye["hits"],True)
    obs=tuple(eye["counts"])+v
    print(obs,desc)
    result={k:compare(g,obs) for k,g in data.items()}
    for k,row in result.items():
        print(k,row["upper"],row["adjusted"],row["joint"],row["own"])
    save("same_map.json",dict(eyes=obs,runs=desc,cells=result,seconds=perf_counter()-start))
    print("seconds",perf_counter()-start)
