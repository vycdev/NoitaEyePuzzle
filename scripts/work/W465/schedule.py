"""Common insertion schedules and the shorter-quote diagnostic."""
from collections import Counter
import json
from itertools import combinations
from functools import lru_cache
from screen import OUT,Q,MENU,source,menus,check
from robust import cover
from replay import physical,NAMES,edges


def optimum(x,y):
    # Keep every position realizing each chosen edge, with the first edge forced.
    weights = Counter(zip(x,y))
    left = sorted(set(x)-{x[0]})
    @lru_cache(None)
    def matching(k,used):
        if k==len(left):
            return 0
        i = left[k]
        ans = matching(k+1,used)
        for j in set(y):
            if (i,j) in weights and not (used>>j & 1):
                ans = max(ans,weights[i,j]+matching(k+1,used | 1<<j))
        return ans
    length = weights[x[0],y[0]] + matching(0,1<<y[0])
    conflicts = edges(x)^edges(y)
    deleted = cover(len(x),[(j,) if i==0 else (i,j) for i,j in conflicts])
    keep = [i for i in range(len(x)) if i not in deleted]
    assert 0 in keep and len(keep)==length
    assert edges([x[i] for i in keep]) == edges([y[i] for i in keep])
    return keep


def path(s,x):
    def extend(i,indices):
        if len(indices)==len(s):
            return indices
        for j in range(i,len(x)-len(s)+len(indices)+1):
            if all((s[h]==s[len(indices)])==(x[t]==x[j]) for h,t in enumerate(indices)):
                ans = extend(j+1,indices+[j])
                if ans:
                    return ans
        return None
    return extend(1,[0])


def fixed(b):
    summary = []
    for a in range(2):
        eligible = [[i for i,(u,v) in enumerate(zip(b[k],b[k+1])) if i>=a and u==v] for k in (0,2)]
        both = sorted(set.intersection(*map(set,eligible)))
        keep = optimum(*[[b[k][i] for i in both] for k in (0,2)])
        print(a,eligible,both,keep)
        assert len(keep)<20
        hits = []
        for j,(q,sp,start,d) in enumerate(MENU):
            if a!=start:
                continue
            s = source(Q[q],sp,d)
            pairpaths = []
            for k,ind in zip((0,2),eligible):
                track = [b[k][i] for i in ind]
                pick = path(s,track)
                if pick:
                    assert edges(s)==edges([track[i] for i in pick])
                pairpaths.append([ind[i] for i in pick] if pick else None)
            hits.append((j,pairpaths))
        print([(i,[bool(p) for p in paths]) for i,paths in hits])
        summary.append(dict(eligible=eligible, both=both, witness=[both[i] for i in keep], hits=hits))
    return summary


def prefix(b):
    limits = json.loads((OUT/"capacity.json").read_text())
    def measure(qs):
        lengths = []
        for q,sp,a,d in MENU:
            s = source(qs[q],sp,d)
            n = len(s)
            for k in (0,2):
                f,err = check(s,b[k][a:])
                if err:
                    n = min(n,err[2])
                f,_ = check(s[:n],b[k][a:])
                _,err = check(s[:n],b[k+1][a:],f)
                if err:
                    n = min(n,err[2])
            bound = limits[a]["joint"]
            assert all(len(set(c[a:a+bound]))==bound for c in b)
            assert n == next((i for i in range(bound) if s[i] in s[:i]),bound)
            lengths.append(n if n>=3 else 0)
        return lengths
    lengths = measure(Q)
    whole = []
    for n,(q,sp,a,d) in zip(lengths,MENU):
        words = Q[q].split()
        whole.append([k for k in range(1,len(words)+1) if len((" "*sp).join(words[:k]))<=n])
    hist = Counter(max(measure(qs)) for qs in menus())
    count = sum(len(source(Q[q],sp,d))-2 for q,sp,a,d in MENU)
    print(count,lengths,whole,hist)
    return dict(count=count,lengths=lengths,whole=whole,hist=hist,
                p=(1+sum(v for k,v in hist.items() if k>=max(lengths)))/1000)


if __name__=="__main__":
    bodies = physical()
    b = [bodies[k] for k in NAMES]
    (OUT/"schedule.json").write_text(json.dumps(dict(fixed=fixed(b),prefix=prefix(b)),indent=1)+"\n")
