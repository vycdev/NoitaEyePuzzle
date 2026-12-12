"""Minimum masks and minimum refuting subcertificates."""
from itertools import product, combinations
from collections import Counter
import json
from time import perf_counter
from price import OUT, atlas, offsets, shape, solve, prices
from wheelcheck import wheel, replay


def stress():
    count = Counter()
    for p,q in product(range(17),repeat=2):
        if p==q:
            continue
        l,r = list(wheel(p,34,83)),list(wheel(q,34,83))
        d = [v[u.index(0)] for u,v in zip(l,r)]
        free = set(range(34))
        pairs = []
        for i,j in combinations(range(34),2):
            if i in free and j in free and j>i+1 and d[i]!=d[j]:
                pairs.append((i,j))
                free.difference_update((i,j))
            if len(pairs)==4:
                break
        assert len(pairs)==4
        for e in (1,3,4):
            s = list(range(34))
            for i,j in pairs[:e]:
                s[j]=i
            s = shape(s)
            # Physical generator uses largest available site first.
            X,Y = [],[]
            for i,c in enumerate(s):
                if c==len(X):
                    x = next(x for x in reversed(range(83)) if x not in X and r[i][l[i].index(x)] not in Y)
                    X.append(x)
                    Y.append(r[i][l[i].index(x)])
            replay(s,p,q,dict(X=X,Y=Y,edits=sorted(j for i,j in pairs[:e]),cost=e),83)
            cells = list(prices(s,q-p))
            assert cells[p]['cost']==e
            best=min(c['cost'] for c in cells)
            assert best<=e
            count[f'{e} to {best}']+=1
        z = shape([i if i%2 else 0 for i in range(34)])
        t = solve(z,d)
        replay(z,p,q,t,83)
        assert t['cost']==17-max(Counter(d[::2]).values())>=3
        count[f"alternating {t['cost']}"]+=1
    return count


def feasible_masks(s,d):
    blocks=[]
    for c in range(max(s)+1):
        ids = [i for i,v in enumerate(s) if v==c]
        h = Counter(d[i] for i in ids)
        blocks.append([v for v in h if h[v]==max(h.values())])
    for diff in product(*blocks):
        X,Y=[],[]
        for v in diff:
            x = next(x for x in range(83) if x not in X and (x+v)%83 not in Y)
            X.append(x)
            Y.append((x+v)%83)
        edits = [i for i,c in enumerate(s) if d[i]!=diff[c]]
        yield dict(X=X,Y=Y,edits=edits,cost=len(edits))


def core_and_audit(s,gap,best,expected):
    # Deletions hit all edges joining incompatible visits within a class.
    visits = sorted(i for i,c in enumerate(s) if s.count(c)>1)
    graphs = []
    for p in range(17):
        q = (p+gap)%17
        l,r = list(wheel(p,len(s),83)),list(wheel(q,len(s),83))
        bad = [(1<<i)|(1<<j) for i,j in combinations(visits,2) if s[i]==s[j] and
               r[i][l[i].index(0)]!=r[j][l[j].index(0)]]
        graphs.append(bad)
    def allows(m):
        return any(all(m&e for e in edges) for edges in graphs)
    for k in range(best+1):
        actual = {z for z in combinations(visits,k) if allows(sum(1<<i for i in z))}
        assert actual == (expected if k==best else set())
    # Precompute which retained subsets admit some phase with zero edits.
    ok = [sum(1<<i for i in z) for z in combinations(visits,2)]
    full = sum(1<<i for i in visits)
    for size in range(3,len(visits)+1):
        found=[]
        for z in combinations(visits,size):
            m = sum(1<<i for i in z)
            if any(sum(s[i]==v for i in z)==1 for v in set(s[i] for i in z)):
                continue
            if not any(allows((full^m)|t) for t in ok if m&t==t):
                found.append(z)
        if found:
            return dict(size=size,number=len(found),first=found[0])
    raise AssertionError('missing contradiction')


def masks():
    legs = iter(atlas())
    results = {}
    for pid,m,a,x in legs:
        _,n,b,y = next(legs)
        s = shape(x)
        allcells = list(prices(s,b-a))
        best = min(t['cost'] for t in allcells)
        w = offsets(len(x))
        choices=set()
        seen=0
        for t in allcells:
            if t['cost']!=best:
                continue
            p,q = t['p'],t['q']
            d = [(v-u)%83 for u,v in zip(w[p],w[q])]
            for cell in feasible_masks(s,d):
                assert cell['cost']==best
                replay(s,p,q,cell,83)
                choices.add(tuple(cell['edits']))
                seen+=1
        row=dict(cost=best,phase_masks=seen,masks=len(choices),
                 must=sorted(set.intersection(*map(set,choices))),
                 may=sorted(set.union(*map(set,choices))))
        if best>2:
            row['core']=core_and_audit(s,b-a,best,choices)
        results[pid]=row
    return results


if __name__=='__main__':
    for run in (masks,stress):
        start=perf_counter()
        data=run()
        sec=perf_counter()-start
        print(run.__name__,data,sec,flush=True)
        (OUT/(run.__name__+'.json')).write_text(json.dumps(dict(data=data,seconds=sec),indent=2)+'\n')
