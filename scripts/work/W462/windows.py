"""Fixed-coordinate equality-only comparison for W462."""
import json
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter
from corners import load, mapping, V, solve, OUT
from extend import A
from alignment import label

PUBLIC = Path("results/coreskel3_1225_20261109/SKELETON1225.json")


def pattern(seq):
    rank = {}
    return [rank.setdefault(x,len(rank)) for x in seq]


def same(a,b):
    if len(a)!=len(b):
        return False
    f,g = {},{}
    for x,y in zip(a,b):
        if f.setdefault(x,y)!=y or g.setdefault(y,x)!=x:
            return False
    return True


def extract(data):
    doc = json.loads(PUBLIC.read_text())
    body = [p[1:] for p in data.values()]
    assert list(map(len,body))==doc["body_lengths"]
    spans = []
    for k,w in enumerate(doc["windows"]):
        a = body[w["i"]][w["start"]:w["end"]]
        b = body[w["j"]][w["other_start"]:w["other_end"]]
        assert len(a)==len(b)==w["length"] and w["clause"]==k
        spans.append((a,b))
    assert len(spans)==18
    return spans


def evaluate(spans,up,down,reference):
    valid,stable = [],[]
    witness = None
    for k,(left,right) in enumerate(spans):
        a,b = [[(up,down)[s][x] for s,x in span] for span in (left,right)]
        pa,pb = pattern(a),pattern(b)
        assert (pa==pb)==same(a,b)
        if pa==pb:
            valid.append(k)
            if pa==reference[k]:
                stable.append(k)
        elif witness is None:
            i,j = next((i,j) for j in range(len(a)) for i in range(j)
                       if (a[i]==a[j])!=(b[i]==b[j]))
            witness = dict(clause=k,positions=[i,j],left=[a[i],a[j]],right=[b[i],b[j]])
    return dict(valid=valid,stable=stable,witness=witness)


def main():
    data = load()
    spans = extract(data)
    ref = [pattern([x for s,x in a]) for a,b in spans]
    assert len(evaluate(spans,A[719],A[719],ref)["stable"])==18
    broken = ref[0].copy()
    i = next(i for i,x in enumerate(broken) if x in broken[:i])
    broken[i] = -1
    assert pattern(ref[0])!=pattern(broken) and not same(ref[0],broken)
    result = {"orders":{}}
    for i,j in product(range(6),repeat=2):
        result["orders"][label(i)[-3:]+"/"+label(j)[-3:]] = evaluate(spans,A[i],A[j],ref)
    print("orders",Counter(len(r["valid"]) for r in result["orders"].values()))
    cache = {}
    for b,f in enumerate(("raw","body")):
        panels = [p[b:] for p in data.values()]
        edges = {(y,x) if s else (x,y) for p in panels
                 for (s,x),(t,y) in zip(p,p[1:]) if s!=t}
        U = {x for p in panels for side,x in p if not side}
        hist,valid,stable = Counter(),Counter(),Counter()
        small = {}
        for vi,v in enumerate(V):
            for g in solve(edges,v):
                h = vi,*g
                up = mapping(h)
                n = len(set(range(83))|{up[x] for x in U})
                if h not in cache:
                    cache[h] = evaluate(spans,up,A[0],ref)
                r = cache[h]
                hist[len(r["valid"])] += 1
                valid[n] += int(len(r["valid"])==18)
                stable[n] += int(len(r["stable"])==18)
                if n<=86:
                    small[n] = r
        assert sum(hist.values())==[10666,11865][b]
        result[f] = dict(passing_windows=hist,all_valid=+valid,all_stable=+stable,small=small)
        print(f,hist,+valid,+stable,small[84])
    (OUT/"windows.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    start = perf_counter()
    main()
    print("seconds",perf_counter()-start)
