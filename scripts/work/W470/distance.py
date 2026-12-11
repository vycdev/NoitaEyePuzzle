"""Follow-up C. Compile all legal branching choices once for fixed counts."""
from functools import lru_cache
from screen import (OUT, load, graphs, project, certificate, null, rng, clean, Counter,
                    time, json)


def blocks(bodies,i):
    g = rng('block',i)
    result = []
    for r in bodies:
        pieces = [r[j:j+8] for j in range(24,len(r),8)]
        while True:
            g.shuffle(pieces)
            s = r[:24] + sum(pieces,[])
            if clean(s):
                break
        assert Counter(s) == Counter(r)
        result.append(s)
    return result


def compile_dp(edges):
    # State 0 is an empty matching. -1 denotes infeasibility.
    plan = [[]]

    @lru_cache(None)
    def visit(indices, k):
        if not k:
            return 0
        degree = Counter(x for i in indices for x in edges[i])
        if len(degree) < 2*k:
            return -1
        pivot = max(degree,key=degree.get)
        others = tuple(i for i in indices if pivot not in edges[i])
        options = [(visit(others,k),len(edges))]
        for i in indices:
            if pivot in edges[i]:
                a,b = edges[i]
                sub = tuple(j for j in others if a not in edges[j] and b not in edges[j])
                options.append((visit(sub,k-1),i))
        options = [(s,i) for s,i in options if s != -1]
        if not options:
            return -1
        plan.append(options)
        return len(plan)-1
    end = visit(tuple(range(len(edges))),7)
    assert end > 0

    def evaluate(cost):
        w = cost + [0]
        values = [0]
        for options in plan[1:]:
            values.append(min(values[s]+w[i] for s,i in options))
        j = end
        solution = []
        while j:
            j,i = next((s,i) for s,i in plan[j] if values[s]+w[i] == values[j])
            if i < len(edges):
                solution.append(edges[i])
        assert len(solution)==7 and len(set(sum(solution,())))==14
        return values[end],solution
    return evaluate


def enumerate_min(costs):
    # Edge subsets in lexicographic order, independent of vertex elimination.
    edges = list(costs)
    count, best = 0, 100000

    def rec(first, occupied, k, score):
        nonlocal count, best
        if not k:
            count += 1
            best = min(best,score)
            return
        for i in range(first,len(edges)-k+1):
            a,b = edges[i]
            mask = (1<<a)|(1<<b)
            if not occupied & mask:
                rec(i+1,occupied|mask,k-1,score+costs[a,b])
    rec(0,0,7,0)
    return count,best


def breaks(seq):
    return sum(a==b for r in seq for a,b in zip(r,r[1:]))


def floor_cost(seq,a,b):
    return sum(max(0, abs(r.count(a)-r.count(b))-1) for r in seq)


def main():
    start = time.monotonic()
    bodies, labels = load()
    rows = [r[24:] for r in bodies]
    g = graphs(rows,labels)
    edges = g['exposed']
    evaluate = compile_dp(edges)
    floors = [floor_cost(project(rows,*e),*e) for e in edges]
    forecasts = {e:sum(len(r[1:]) for r in project(rows,*e))
                 for e in __import__('itertools').combinations(labels,2)}

    def score(packet, detail=False):
        suffix = [r[24:] for r in packet]
        graph = graphs(suffix,labels)
        assert graph['exposed']==edges
        strict = graph['strict']
        weakest = -1
        for t in sorted({forecasts[e] for e in strict},reverse=True):
            if certificate([e for e in strict if forecasts[e]>=t])['size']>=7:
                weakest = t
                break
        costs = [breaks(project(suffix,*e)) for e in edges]
        assert all(x>=y for x,y in zip(costs,floors))
        best, selected = evaluate(costs)
        if not detail:
            return weakest,best
        for (a,b),cost in zip(edges,costs):
            total = 0
            for r in suffix:
                last = None
                for x in r:
                    if x==a or x==b:
                        total += last==x
                        last = x
            assert total == cost
        lower, witness = evaluate(floors)
        n,m = enumerate_min(dict(zip(edges,costs)))
        assert m==best and (n,lower)==enumerate_min(dict(zip(edges,floors)))
        by_cost = {}
        for t in range(max(costs)+1):
            by_cost[t] = certificate([e for e,w in zip(edges,costs) if w<=t])
            if by_cost[t]['size']>=7:
                break
        return dict(score=(weakest,best), lower=lower, lower_witness=witness, selected=selected,
                    matchings=n, by_cost=by_cost, edges=list(zip(edges,floors,costs,[forecasts[e] for e in edges])))

    eye = score(bodies,True)
    result = dict(eye=eye)
    print(eye['score'],eye['lower'],eye['matchings'],flush=True)
    tails = {}
    for name,make in [('null',null),('block',blocks)]:
        scores = [score(make(bodies,i)) for i in range(399)]
        result[name] = scores
        t,b = eye['score']
        tails[name+'_strict']=(1+sum(x>=t for x,y in scores))/400
        tails[name+'_breaks']=(1+sum(y<=b for x,y in scores))/400
    adj = {}
    last = 0
    for i,k in enumerate(sorted(tails,key=tails.get)):
        last = min(1,max(last,(4-i)*tails[k]))
        adj[k]=last
    result.update(seconds=time.monotonic()-start,tails=tails,holm=adj)
    print(tails,adj,result['seconds'])
    (OUT/'distance.json').write_text(json.dumps(result)+'\n')


if __name__ == '__main__':
    main()
