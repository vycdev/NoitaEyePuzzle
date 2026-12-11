"""Independent decision procedure on the DAG of equal-label coordinate pairs."""
import json
from functools import lru_cache
from screen import MENU, OUT, Q, source, menus
from replay import NAMES, physical, edges


def feasible(s, x, y):
    if x[0]!=y[0]:
        return False
    n = len(s)
    # Construct every matching point, not just earliest occurrences.
    points = [(i,j,v) for i,v in enumerate(x) for j,w in enumerate(y) if v==w]
    successors = [[h for h,(a,b,_) in enumerate(points) if a>i and b>j] for i,j,v in points]
    height = [0]*len(points)
    tail = [0]*len(points)
    for h in reversed(range(len(points))):
        height[h] = 1+max((height[k] for k in successors[h]),default=0)
        for k in successors[h]:
            tail[h] |= 1<<points[k][2]
    first = [s.index(t) for t in s]
    needed = [sorted(set(first[k:]) & set(range(k))) for k in range(n+1)]

    @lru_cache(None)
    def visit(h,k,banned,active):
        if k==n:
            return True
        if height[h]<=n-k:
            return False
        binding = dict(zip(needed[k],active))
        for t in successors[h]:
            if height[t]<n-k:
                continue
            value = points[t][2]
            if first[k]==k:
                if banned>>value & 1:
                    continue
                binding[k] = value
            elif binding[first[k]]!=value:
                continue
            carried = tuple(binding[index] for index in needed[k+1])
            if any(not (tail[t]>>v & 1) for v in carried):
                continue
            if visit(t,k+1,(banned | 1<<value) & tail[t],carried):
                return True
        return False
    answer = visit(0,1,(1<<x[0]) & tail[0],(x[0],) if needed[1] else ())
    visit.cache_clear()
    return answer


def main():
    report = json.loads((OUT/"padding.json").read_text())
    b = physical()
    for setting,r in zip(MENU,report["rows"]):
        q,sp,a,d = setting
        s = source(Q[q],sp,d)
        for k,p in zip((0,2),r["paths"]):
            x,y = b[NAMES[k]][a:], b[NAMES[k+1]][a:]
            if p is not None:
                z = []
                for i,j in p["path"]:
                    assert x[i]==y[j]
                    z.append(x[i])
                assert len(z)==len(s) and edges(z)==edges(s)
                assert p["path"][0]==[0,0]
                assert all(i<u and j<v for (i,j),(u,v) in zip(p["path"],p["path"][1:]))
                bound = len(s)+p["cost"]-1
                assert max(p["path"][-1])==bound
                x,y = x[:bound],y[:bound]
            assert not feasible(s,x,y), (setting,k)
        print(setting,"verified",flush=True)
    threshold = report["best"]
    if threshold is not None:
        @lru_cache(None)
        def both(s,a):
            end = a+len(s)+threshold
            return all(feasible(s,b[NAMES[k]][a:end],b[NAMES[k+1]][a:end]) for k in (0,2))
        def canon(s):
            return tuple(s.index(t) for t in s)
        hits = sum(any(both(canon(source(qs[q],sp,d)),a) for q,sp,a,d in MENU) for qs in menus())
        assert hits>=report["certified"]
        print("null",hits)
        (OUT/"padding_check.json").write_text(json.dumps(dict(checked=48,at_least_as_good=hits,
                                                               p=(hits+1)/1000))+"\n")


if __name__=="__main__":
    main()
