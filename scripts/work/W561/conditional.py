"""Descriptive conditioning checks, with literal recoding and full name replay."""
from itertools import combinations, permutations
from time import perf_counter
import json
import numpy as np
from replay import ROOT, recover, edges, ABC, code, random

def tally(counts, graph, classes, vowel=False):
    totals = []
    for k in (0,2):
        pairs = graph[k]
        if vowel:
            pairs = [(i,j) for i,j in pairs if classes[i]!=4 and classes[j]!=4 and i%29!=j%29]
        weights = [int(counts[i])*int(counts[j]) for i,j in pairs]
        totals.append((sum(w for (i,j),w in zip(pairs,weights) if classes[i]==classes[j]),sum(weights)))
    (n,a),(m,b) = totals
    return dict(parts=totals,D=n/a-m/b,numerator=n*b-m*a,denominator=a*b)


def fast(f, graph, c):
    z = []
    for k in (0,2):
        i,j = np.array(graph[k]).T
        w = f[:,i]*f[:,j]
        z.extend([w[:,c[i]==c[j]].sum(axis=1),w.sum(axis=1)])
    n,a,m,b = z
    return n*b-m*a,a*b


def harmony(count, graph, c):
    v = [i for i in range(29) if c[i]!=4]
    eye = tally(count,graph,c,True)
    obs = eye["numerator"]
    first = []
    for back in combinations(v,3):
        others = sorted(set(v)-set(back))
        for front in combinations(others,3):
            colors = [1 if i in back else 2 if i in front else 3 if i in v else 4 for i in range(29)]
            first.append(tally(count,graph,colors*3,True)["numerator"])
    # Independent route using mismatch counts and all literal names.
    lookup = {i:j for j,i in enumerate(v)}
    a,b = [x[1] for x in eye["parts"]]
    h = np.zeros((8,8),dtype=np.int64)
    for k,mult in [(0,-b),(2,a)]:
        for i,j in graph[k]:
            if i%29 in lookup and j%29 in lookup and i%29!=j%29:
                h[lookup[i%29],lookup[j%29]] += mult*count[i]*count[j]
    names = np.array(list(permutations(v)))
    colors = c[names]
    r = ((colors[:,:,None]!=colors[:,None,:])*h).sum(axis=(1,2))
    assert np.array_equal(np.sort(r),np.repeat(sorted(first),72))
    return dict(eye=eye,upper=sum(x>=obs for x in first),ties=first.count(obs),total=len(first))


def main():
    start = perf_counter()
    wires,t = recover()
    graph = edges(t)
    c = code((ABC*3)[:83])
    payload = [w[1:] for w in wires]
    count = lambda rows: np.bincount(sum(rows,[]),minlength=83)
    f = count(payload)
    eye = tally(f,graph,c)
    cond = harmony(f,graph,c)
    g = random("usage",0)
    free = np.delete(np.arange(83),66)
    scores = []
    top = ties = 0
    # Compare ratios with Python integer products to avoid int64 overflow.
    flat = np.array(sum(wires,[]))
    for block in range(0,9999,256):
        n = min(256,9999-block)
        labels = np.tile(np.arange(83),(n,1))
        labels[:,free] = np.array([g.permutation(free) for _ in range(n)])
        moved = np.empty_like(labels)
        np.put_along_axis(moved,labels,np.tile(f,(n,1)),axis=1)
        full = labels[:,flat]
        heads = np.cumsum([0]+[len(w) for w in wires[:-1]])
        assert np.all(full[:,heads]==66)
        again = np.array([np.bincount(row,minlength=83) for row in full])
        again[:,66] -= 9
        assert np.array_equal(moved,again)
        num,den = fast(moved,graph,c)
        replay = tally(again[0],graph,c)
        assert replay["numerator"]==num[0] and replay["denominator"]==den[0]
        for x,y in zip(num.tolist(),den.tolist()):
            d = x*eye["denominator"]-y*eye["numerator"]
            top += d>=0
            ties += d==0
            scores.append(x/y)
    result = dict(eye=eye,harmony=cond,equal=tally([1]*83,graph,c),
                  usage=dict(upper=top,ties=ties,p=(top+1)/10000,mean=float(np.mean(scores)),
                             sd=float(np.std(scores))),
                  omit=[tally(count(payload[:i]+payload[i+1:]),graph,c) for i in range(9)],
                  late=tally(count([w[24:] for w in wires]),graph,c),seconds=perf_counter()-start)
    print(result)
    (ROOT/"conditional.json").write_text(json.dumps(result,indent=2)+"\n")

if __name__ == "__main__":
    main()
