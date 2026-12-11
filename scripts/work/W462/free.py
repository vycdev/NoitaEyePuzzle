"""Stress-test a free up-type transposition against all fixed comparisons."""
from collections import Counter
import json
from itertools import combinations
from time import perf_counter
from extend import OUT, load
from check import WIN, lcp, spans
from windows import pattern

SWAPS = list(combinations(range(83),2))
INDEX = {t:i for i,t in enumerate(SWAPS)}
ALL = (1<<len(SWAPS))-1
MOVED = [sum(1<<i for i,t in enumerate(SWAPS) if x in t) for x in range(83)]


def flips(a,b):
    (s,x),(t,y) = a,b
    if s==t:
        return 0
    return MOVED[x] if x==y else 1<<INDEX[min(x,y),max(x,y)]


def invariant(pairs):
    ok = ALL
    for a,b in pairs:
        ok &= ~flips(a,b)
    return ok


def masks(data,b):
    body = [p[1:] for p in data]
    edges = invariant((x,y) for p in data for x,y in zip(p[b:],p[b+1:]))
    heads = ALL
    for a,c in combinations(body,2):
        for x,y in zip(a,c):
            heads &= ~flips(x,y)
            if x[1]!=y[1]:
                break
    valid = stable = ALL
    for w in WIN:
        a = body[w["i"]][w["start"]:w["end"]]
        c = body[w["j"]][w["other_start"]:w["other_end"]]
        for i,j in combinations(range(len(a)),2):
            x,y = flips(a[i],a[j]),flips(c[i],c[j])
            valid &= ~(x^y)
            stable &= ~(x|y)
    return edges,heads,valid,stable


def main(data,b):
    ref = [[x for s,x in p[1:]] for p in data]
    def prefix(seq):
        return [lcp(a,c) for a,c in combinations(seq,2)]
    def fixed(seq):
        return [pattern(seq[w["i"]][w["start"]:w["end"]]) for w in WIN]
    base = prefix(ref),fixed(ref)
    expected = masks(data,b)
    stages = Counter()
    witnesses = []
    moved = set()
    for k,(i,j) in enumerate(SWAPS):
        swap = {i:j,j:i}
        seq = [[swap.get(x,x) if s==0 else x for s,x in p] for p in data]
        assert {x for p in seq for x in p[b:]}==set(range(83))
        body = [p[1:] for p in seq]
        clean = all(x!=y for p in seq for x,y in zip(p[b:],p[b+1:]))
        heads = prefix(body)==base[0]
        valid = all(spans(body[w["i"]],body[w["j"]],w) for w in WIN)
        stable = valid and fixed(body)==base[1]
        assert [clean,heads,valid,stable]==[bool(z>>k&1) for z in expected]
        stages["clean"] += clean
        stages["clean_headers"] += clean and heads
        stages["joint"] += clean and heads and valid
        stages["joint_stable"] += clean and heads and stable
        if clean and heads and valid:
            moved.update((i,j))
            if stable and len(witnesses)<3:
                witnesses.append([i,j])
    return dict(counts=stages,moved=len(moved),unmoved=sorted(set(range(83))-moved),
                stable_examples=witnesses)


if __name__=="__main__":
    start = perf_counter()
    data = list(load().values())
    result = {f:main(data,b) for b,f in enumerate(("raw","body"))}
    print(result)
    (OUT/"free.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("seconds",perf_counter()-start)
