"""Check the panel exception from rows and the five-span certificate from CSV."""
import csv
from itertools import permutations, product, combinations
import json
from pathlib import Path
from time import perf_counter

OUT = Path("results/work/W462")
WIN = json.loads(Path("results/coreskel3_1225_20261109/SKELETON1225.json").read_text())["windows"]
P = list(permutations(range(5)))
V = list(permutations(range(3)))


def spans(a,b,w):
    i,j,n = w["start"],w["other_start"],w["length"]
    x,y = a[i:i+n],b[j:j+n]
    return len(set(x))==len(set(y))==len(set(zip(x,y)))


def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))


def rows(m):
    for upper,lower in zip(m["rows"][::2],m["rows"][1::2]):
        for i in range(0,len(upper),3):
            yield 0,(upper[i],upper[i+1],lower[i])
            if i+2<len(upper):
                yield 1,(lower[i+2],lower[i+1],upper[i+2])


def panels(b):
    data = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    names = list(data)
    bodies = [m["values"][1:] for m in data.values()]
    domains = []
    sizes = {}
    for name,m in data.items():
        d = list(rows(m))
        assert [25*x+5*y+z for s,(x,y,z) in d]==m["values"]
        choices = []
        available = 0
        for p,u,v in product(P,V,V):
            seq = []
            for side,t in d[b:]:
                i,j,k = (u,v)[side]
                value = p[t[i]]*25+p[t[j]]*5+p[t[k]]
                if value>82:
                    break
                seq.append(value)
            else:
                available += 1
                if all(x!=y for x,y in zip(seq,seq[1:])):
                    choices.append(((p,u,v),seq))
        domains.append(choices)
        sizes[name] = [available,len(choices)]
    def test(assign):
        full = set().union(*(set(x) for key,x in assign))==set(range(83))
        seq = [x[1-b:] for key,x in assign]
        ok = [spans(seq[w["i"]],seq[w["j"]],w) for w in WIN]
        changes = {}
        for i,j in combinations(range(9),2):
            a,c = lcp(bodies[i],bodies[j]),lcp(seq[i],seq[j])
            if a!=c:
                changes[names[i]+"/"+names[j]] = [a,c]
        return dict(full=full,windows=sum(ok),changes=changes,
                    changed_values=[sum(x!=y for x,y in zip(left,right))
                                    for left,right in zip(bodies,seq)])
    trials = [test(x) for x in product(*domains)]
    # Independently join in reverse order, dropping incompatible partial tuples.
    def join(tail):
        i = 8-len(tail)
        if i<0:
            return int(len(set().union(*map(set,tail)))==83)
        total = 0
        for key,seq in domains[i]:
            a = seq[1-b:]
            if any(lcp(a,c[1-b:])!=lcp(bodies[i],bodies[j])
                   for j,c in enumerate(tail,i+1)):
                continue
            if all(spans(a,tail[w["j"]-i-1][1-b:],w) for w in WIN if w["i"]==i):
                total += join([seq]+tail)
        return total
    survivors = join([])
    assert survivors==sum(t["full"] and t["windows"]==18 and not t["changes"] for t in trials)
    assert [i for i,d in enumerate(domains) if len(d)>1]==[3]
    assert domains[3][1][0]==(P[0],V[1],V[0])
    return dict(local_contained_clean=sizes,trials=trials,survivors=survivors,
                west2_windows=sum(3 in (w["i"],w["j"]) for w in WIN))


def certificate():
    with open("data/derived/trigrams.csv") as f:
        panels = {}
        for row in csv.DictReader(f):
            if int(row["index"]):
                panels.setdefault(row["message"],[]).append(
                    (row["type"],tuple(map(int,row["digits_base5"]))))
    data = list(panels.values())
    chosen = json.loads((OUT/"isolate.json").read_text())["minimum"]["first"]
    constraints = []
    for k in chosen:
        w = WIN[k]
        left = data[w["i"]][w["start"]:w["end"]]
        right = data[w["j"]][w["other_start"]:w["other_end"]]
        for i,j in combinations(range(w["length"]),2):
            def event(seq):
                (a,x),(b,y) = seq[i],seq[j]
                if a==b:
                    return x==y
                return (x,y) if a=="up" else (y,x)
            x,y = event(left),event(right)
            if x!=y:
                constraints.append((x,y))
    # Fix the first two digit permutations. Pre-index only events whose
    # first two outputs agree. A lone active event in an equivalence
    # must be false, two active events must have matching truth values.
    allbits = (1<<120)-1
    match = [[sum(1<<i for i,p in enumerate(P) if p[x]==y) for y in range(5)] for x in range(5)]
    survivors = []
    for v in V:
        table = [[[] for _ in P] for _ in P]
        for i,(x,y) in enumerate(constraints):
            for e in (x,y):
                if type(e)==bool:
                    if e:
                        for row in table:
                            for cell in row:
                                cell.append((i,allbits))
                    continue
                a,b = e
                possible = [[j for j,p in enumerate(P) if p[a[v[t]]]==b[t]] for t in (0,1)]
                for p,q in product(*possible):
                    table[p][q].append((i,match[a[v[2]]][b[2]]))
        for p,row in enumerate(table):
            for q,cell in enumerate(row):
                bad = {}
                for i,m in cell:
                    bad[i] = bad.get(i,0)^m
                ok = allbits
                for m in bad.values():
                    ok &= ~m
                    if not ok:
                        break
                for r in range(ok.bit_length()):
                    if ok>>r&1:
                        survivors.append((v,p,q,r))
    assert survivors==[(V[0],0,0,0)]
    assert all(spans(*[[d for side,d in data[w[r]]] for r in ("i","j")],w)
               for w in (WIN[k] for k in chosen))
    return dict(clauses=chosen,constraints=len(constraints),survivors=survivors)


if __name__=="__main__":
    start = perf_counter()
    result = dict(raw=panels(0),body=panels(1),certificate=certificate())
    print(result)
    (OUT/"check.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("seconds",perf_counter()-start)
