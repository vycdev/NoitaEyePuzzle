"""Clock-specific freely recombinable pairs, matching/cover certificates."""
from audit import *
from collections import defaultdict,deque

PERIODS = [2,4,8,16,32,64,0]


def edges(xs,d):
    left = defaultdict(list)
    for i,(t,a,b) in enumerate(xs):
        left[t%d if d else t,a].append(i)
    adj = defaultdict(set)
    for i,(t,a,b) in enumerate(xs):
        for j in left[(t+1)%d if d else t+1,b]:
            u,v = (j,i) if t%2 else (i,j)
            adj[u].add(v)
    return adj


def solve(adj):
    # Repeated breadth-first paths from the whole unmatched left set.
    # Final alternating reachability constructs a minimum vertex cover.
    matching = {}
    free = set(adj)
    while True:
        reached = free.copy()
        q = deque(sorted(free))
        pred = {}
        end = None
        while q and end is None:
            u = q.popleft()
            for v in adj[u]:
                if v in pred:continue
                pred[v] = u
                if v not in matching:
                    end = v
                    break
                x = matching[v]
                if x not in reached:
                    reached.add(x)
                    q.append(x)
        if end is None:
            return [(u,v) for v,u in matching.items()], (set(adj)-reached)|set(pred)
        reverse = {u:v for v,u in matching.items()}
        while True:
            u = pred[end]
            matching[end] = u
            if u in free:
                free.remove(u)
                break
            end = reverse[u]


def cross(xs):
    groups = defaultdict(list)
    for j,(t,a,b) in enumerate(xs):
        groups[a].append(j)
    return [(abs(xs[j][0]-t-1),min(i,j),max(i,j))
            for i,(t,a,b) in enumerate(xs) for j in groups[b]]


def check(xs,d,pairs,cover,candidates):
    graph = {(i,j) for delta,i,j in candidates if delta==0 or (d and delta%d==0)}
    assert len({v for pair in pairs for v in pair})==2*len(pairs)==2*len(cover)
    assert all((min(i,j),max(i,j)) in graph for i,j in pairs)
    assert all(i in cover or j in cover for i,j in graph)
    assert all((xs[i][0]+xs[j][0])%2 for i,j in graph)


def controls():
    n = 0
    for i in range(24):
        r = rng("phase",i)
        x = [(t,*r.sample(range(4),2)) for t in range(5) for j in range(2)]
        if i<8:
            x = [(t,a,b+4) for t,a,b in x]
        for d in PERIODS:
            g = edges(x,d)
            m,c = solve(g)
            check(x,d,m,c,cross(x))
            if i<8:assert not c
            opt = next(k for k in range(11) if any(all(u in a or v in a for u in g for v in g[u])
                       for a in itertools.combinations(range(10),k)))
            assert len(c)==opt
            n+=1
    return n


def main():
    start = time.perf_counter()
    results = dict(controls=controls(),periods=PERIODS,loss=[],proof={})
    best = [1000]*len(PERIODS)
    panels = inputs()
    for mask in range(512):
        xs = []
        for j,x in enumerate(panels):
            s = (mask>>j)&1
            xs.extend((k,a,b) for k,(a,b) in enumerate(zip(x[s::2],x[1+s::2])))
        candidates = cross(xs)
        losses = []
        for i,d in enumerate(PERIODS):
            g = edges(xs,d)
            matching,cover = solve(g)
            check(xs,d,matching,cover,candidates)
            losses.append(len(cover))
            if len(cover)<best[i]:
                results["proof"][d] = dict(mask=mask,matching=matching,cover=sorted(cover))
                best[i] = len(cover)
        assert losses==sorted(losses,reverse=True)
        results["loss"].append(losses)
    results["seconds"] = time.perf_counter()-start
    print(results["loss"][0],results["loss"][-1],best,results["seconds"])
    print([sum(x[i]<=20 for x in results["loss"]) for i in range(len(PERIODS))])
    (OUT/"phases.json").write_text(json.dumps(results)+"\n")


if __name__=="__main__":
    main()
