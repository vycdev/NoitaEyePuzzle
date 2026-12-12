"""Exact frequency pair matching sensitivity audit for W561."""
from collections import defaultdict
from math import lcm
import json
from time import perf_counter
import numpy as np
from replay import ROOT, code, edges, recover, random, draw


def charts(s, arm, case, n, f):
    letters = random(arm+"-letter",case)
    binner = random(arm+"-bin",case)
    first = code((s*3)[:83])
    raw = np.tile(first,(n,1))
    order = sorted(range(83),key=lambda j:(f[j],j))
    for j in range(0,83,21):
        cols = order[j:j+21]
        raw[:,cols] = binner.permuted(raw[:,cols],axis=1)
    names = np.resize(letters.permuted(np.tile(code(s),(n,1)),axis=1),(n,29))
    return np.vstack([first,names[:,np.arange(83)%29],raw])


def evaluate(graph, f, s, arm, case, n):
    x = charts(s,"match-"+arm,case,n,f)
    def key(i,j):
        return min(f[i],f[j]),max(f[i],f[j])
    strata = defaultdict(lambda: [[],[]])
    for side,k in enumerate([0,2]):
        for i,j in graph[k]:
            if i%29!=j%29:
                strata[key(i,j)][side].append((i,j))
    both = [(a,b,near,far) for (a,b),(near,far) in strata.items() if near and far]
    scale = lcm(*(len(far) for a,b,near,far in both))
    den = sum(a*b*len(near) for a,b,near,far in both)
    assert den
    exact = [0]*len(x)
    def agreements(pairs):
        i,j = np.array(pairs).T
        return (x[:,i]==x[:,j]).sum(axis=1)
    for a,b,near,far in both:
        diff = len(far)*agreements(near)-len(near)*agreements(far)
        factor = a*b*(scale//len(far))
        exact = [u+v*factor for u,v in zip(exact,diff.tolist())]
    # Alternative pair-by-pair definition, no grouping by endpoints.
    scores = np.zeros(len(x))
    i,j = np.array(graph[2]).T
    cnt = np.array(f)
    d3 = x[:,i]==x[:,j]
    weight = 0
    for a,b in graph[0]:
        ok = (i%29!=j%29)&(((cnt[i]==f[a])&(cnt[j]==f[b]))|((cnt[i]==f[b])&(cnt[j]==f[a])))
        if a%29!=b%29 and ok.any():
            scores += f[a]*f[b]*((x[:,a]==x[:,b])-d3[:,ok].mean(axis=1))
            weight += f[a]*f[b]
    assert weight==den
    scores /= weight
    assert np.max(np.abs(scores-[z/(scale*den) for z in exact]))<1e-12
    assert np.array_equal(scores>=scores[0]-1e-12,[z>=exact[0] for z in exact])
    ex = [sum(z>=exact[0] for z in arm_scores) for arm_scores in (exact[1:n+1],exact[n+1:])]
    p = [(v+1)/(n+1) for v in ex]
    return dict(strata=len(both),near=sum(len(z[2]) for z in both),far=sum(len(z[3]) for z in both),
                weight=den,score=exact[0]/(scale*den),exceed=ex,p=p,
                call=exact[0]>0 and max(p)<=.05 and min(p)<=.025)


if __name__=="__main__":
    start = perf_counter()
    r = json.loads((ROOT/"screen.json").read_text())
    wires,t = recover()
    g = edges(t)
    cases = []
    for case,z in enumerate(r["cases"]):
        assert np.array_equal(np.bincount(sum([w[1:] for w in draw(case)],[])),z["counts"])
        cases.append({a:evaluate(g,z["counts"],z[a]["table"],a,case,199) for a in ("pos","neg")})
    calls = [sum(z[a]["call"] for z in cases) for a in ("pos","neg")]
    eye = evaluate(g,r["counts"],r["eye"]["table"],"eye",0,999)
    result = dict(calls=calls,cases=cases,eye=eye,seconds=perf_counter()-start)
    print(calls,eye,result["seconds"])
    (ROOT/"match.json").write_text(json.dumps(result,indent=2)+"\n")
