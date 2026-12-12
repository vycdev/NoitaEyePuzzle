"""Simultaneously condition on name ties and frequency-class margins."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
import json
from time import perf_counter
from replay import ROOT, recover, edges, ABC, code


def conditioned(labels, original):
    def signature(residues):
        return sorted(labels[i] for r in residues for i in range(r,83,29))
    targets = [signature([j for j in range(29) if original[j]==k]) for k in (1,2,3)]
    choices = [[s for s in combinations(range(29),m) if signature(s)==target]
               for m,target in zip((3,3,2),targets)]
    charts = []
    for b,f,n in product(*choices):
        if len(set(b+f+n)) == 8:
            charts.append(tuple(1 if i in b else 2 if i in f else 3 if i in n else 4 for i in range(29)))
    # Alternate count by assigning one residue at a time, decrementing margins.
    # Multiset subsets are pruned as soon as any quota goes negative.
    values = sorted(set(labels))
    quotas = tuple(tuple(a.count(v) for v in values)+(m,) for a,m in zip(targets,(3,3,2)))
    partials = [Counter(labels[r::29]) for r in range(29)]
    order = sorted(range(29), key=lambda r:sum(all(p[v]<=q[j] for j,v in enumerate(values))
                         for p in [partials[r]] for q in quotas))
    @lru_cache(None)
    def count(i, remaining):
        need = sum(q[-1] for q in remaining)
        if not need:
            return int(not any(map(any,remaining)))
        if 29-i < need:
            return 0
        total = count(i+1,remaining)
        sig = tuple(partials[order[i]][v] for v in values)+(1,)
        for j,q in enumerate(remaining):
            nxt = tuple(a-b for a,b in zip(q,sig))
            if min(nxt)>=0:
                total += count(i+1,remaining[:j]+(nxt,)+remaining[j+1:])
        return total
    assert len(charts)==count(0,quotas) and original in charts
    return charts, list(map(len,choices))


def matrices(g, f, drop=None):
    e1,e3 = [[(i,j) for i,j in g[k] if drop not in (i%29,j%29)] for k in (0,2)]
    def key(i,j):
        return tuple(sorted((f[i],f[j])))
    def add(d,i,j,w):
        d[tuple(sorted((i%29,j%29)))] += w
    def weight(e):
        return sum(f[i]*f[j] for i,j in e)
    primary,match,anchor = [defaultdict(Q) for _ in range(3)]
    for sign,es in [(1,e1),(-1,e3)]:
        total = weight(es)
        for i,j in es:
            add(primary,i,j,Q(sign*f[i]*f[j],total))
    by_counts = defaultdict(list)
    by_anchor = defaultdict(list)
    for i,j in e3:
        if i%29 != j%29:
            by_counts[key(i,j)].append((i,j))
            by_anchor[i,f[j]].append((i,j))
            by_anchor[j,f[i]].append((j,i))
    support = []
    for mat,base,opp in [(match,e1,lambda i,j:by_counts[key(i,j)]),
                         (anchor,e1+[(j,i) for i,j in e1],lambda i,j:by_anchor[i,f[j]])]:
        eligible = [(i,j) for i,j in base if opp(i,j)]
        w = weight(eligible)
        support.append([len(eligible),len(base),w,weight(base)])
        for i,j in eligible:
            z = Q(f[i]*f[j],w)
            add(mat,i,j,z)
            comparisons = opp(i,j)
            for a,b in comparisons:
                add(mat,a,b,-z/len(comparisons))
    assert all(sum(mat.values())==0 for mat in (primary,match,anchor))
    return (primary,match,anchor),support


def detail(mat, chart):
    return [sum((w for (i,j),w in mat.items() if chart[i]==chart[j] and (chart[i]==4)==cc),Q())
            for cc in (True,False)]


def direct(g,f):
    # For each source and endpoint frequency, accumulate signed near and far
    # class matches. Then sum across sources for count-matched comparisons.
    groups = []
    for k in (0,2):
        groups.append([(i,j) for x,y in g[k] for i,j in [(x,y),(y,x)]])
    all_pairs = []
    for arm in range(3):
        data = defaultdict(lambda:[[],[]])
        for a,pairs in enumerate(groups):
            for i,j in pairs:
                if arm and i%29==j%29:
                    continue
                key = (0, (f[i],f[j]), (i,f[j]))[arm]
                data[key][a].append((i,j,f[i]*f[j]))
        valid = [(p,q,sum(w for i,j,w in p),sum(w for i,j,w in q))
                 for p,q in data.values() if p and q]
        all_pairs.append(valid)
    def compare(cls):
        c = cls*3
        def hits(e):
            return sum(w for i,j,w in e if c[i]==c[j])
        for cells in all_pairs:
            yield sum(hits(p)-Q(a*hits(q),b) for p,q,a,b in cells)/sum(a for p,q,a,b in cells)
    return compare


if __name__ == "__main__":
    start = perf_counter()
    wires,t = recover()
    g = edges(t)
    h = Counter(sum([w[1:] for w in wires],[]))
    f = [h[i] for i in range(83)]
    orig = tuple(code(ABC).tolist())
    mats,support = matrices(g,f)
    scoring = direct(g,f)
    details = [detail(mat,orig) for mat in mats]
    obs = list(map(sum,details))
    result = dict(support=support,components=[list(map(float,x)) for x in details],
                  scores=list(map(float,obs)),
                  deletions=[float(sum(detail(matrices(g,f,r)[0][1],orig))) for r in range(29)])
    order = sorted(range(83),key=lambda j:(f[j],j))
    bins = [order.index(j)//21 for j in range(83)]
    for name,labs in [("quartile",bins),("exact",f)]:
        charts,sizes = conditioned(labs,orig)
        upper,ties = [0]*3,[0]*3
        for c in charts:
            ds = [sum(detail(mat,c)) for mat in mats]
            assert ds==list(scoring(c))
            for j,d in enumerate(ds):
                upper[j] += d>=obs[j]
                ties[j] += d==obs[j]
        result[name] = dict(total=len(charts),sizes=sizes,upper=upper,ties=ties,
                            p=[u/len(charts) for u in upper])
    result["seconds"] = perf_counter()-start
    print(result)
    (ROOT/"joint.json").write_text(json.dumps(result,indent=2)+"\n")
