"""Pack overlapping graphic-rank witnesses. All reported bounds use integer verification."""
from collections import defaultdict
from itertools import combinations
import json
from time import monotonic
import warnings

import networkx as nx
import numpy as np
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import csr_matrix
from forest import atlas, canonical, cuts, OUT, rng

warnings.filterwarnings('ignore',category=OptimizeWarning,message='Unrecognized options.*threads.*')
UNIT = 10**8


def chains(edges):
    force = {t:(x,y,i) for i,(t,x,j,y) in enumerate(edges) if j==t+1 and x!=y}
    for i,(t,x,j,y) in enumerate(edges):
        path = [i]
        for s in range(t,j):
            if s not in force:
                break
            a,b,k = force[s]
            x = b if x==a else a if x==b else x
            path.append(k)
        else:
            if x!=y:
                yield tuple(sorted(set(path)))


def separate(edges,windows,b,w):
    # Kruskal separately at every potentially violated interval.
    desc = [int(i) for i in np.argsort(-w,kind='stable') if w[i]>1e-10]
    for a,j in windows:
        p = list(range(83))
        tree = []
        val = 0.
        for i in desc:
            t,x,u,y = edges[i]
            if t<a or u>j:
                continue
            while x!=p[x]:
                x = p[x]
            while y!=p[y]:
                y = p[y]
            if x!=y:
                p[y] = x
                tree.append(i)
                val += w[i]
        limit = (j-a)*b
        if val>limit+1e-7:
            yield val-limit,tuple(sorted(tree)),limit


def certify(edges,b,record):
    # Independent integer arithmetic. Sum lambda*(|F|-limit) minus any overcharge.
    load = [0]*len(edges)
    raw = 0
    for ids,limit,m,kind in record:
        assert len(set(ids))==len(ids) and 0<m
        group = [edges[i] for i in ids]
        if kind=='forest':
            g = nx.Graph()
            g.add_edges_from((x,y) for t,x,u,y in group)
            assert g.number_of_edges()==len(group) and nx.is_forest(g)
            assert b*(max(e[2] for e in group)-min(e[0] for e in group))<=limit
        else:
            assert b==1 and limit==len(ids)-1
            from copies import obstruction
            assert obstruction([(0,group)])
        raw += (len(ids)-limit)*m
        for i in ids:
            load[i] += m
    excess = sum(max(0,x-UNIT) for x in load)
    return raw-excess,excess


def solve(edges,b,extra=False,verbose=False):
    begin = monotonic()
    index = {e:i for i,e in enumerate(edges)}
    windows = {}
    pool = {}
    for a,j,d,f in cuts(edges,b):
        key = tuple(sorted(index[e] for e in f))
        cap = b*(j-a)
        if key not in pool or cap<pool[key][0]:
            pool[key] = (cap,'forest')
        windows[a,j] = True
    if extra:
        for c in chains(edges):
            if c not in pool:
                pool[c] = (len(c)-1,'chain')
    if not pool:
        return dict(lower=0,certificate=[],closed=True)
    best = None
    n = len(edges)
    for it in range(150):
        keys = list(pool)
        rhs = [pool[x][0] for x in keys]
        ptr = np.cumsum([0]+list(map(len,keys)))
        col = [j for x in keys for j in x]
        A = csr_matrix((np.ones(len(col)),col,ptr),shape=(len(keys),n))
        r = linprog(-np.ones(n),A,rhs,bounds=(0,1),method='highs-ds',options={'threads':1})
        assert r.success
        cert = [(keys[i],rhs[i],round(-z*UNIT),pool[keys[i]][1])
                for i,z in enumerate(r.ineqlin.marginals) if z<-.5/UNIT]
        obj,excess = certify(edges,b,cert)
        assert obj/UNIT<=n+r.fun+1e-5
        if best is None or obj>best['integer']:
            best = dict(lower=(obj+UNIT-1)//UNIT,integer=obj,overcharge=excess,certificate=cert)
        new = sorted(separate(edges,windows,b,r.x),reverse=True)
        for _,k,h in new[:400]:
            if k not in pool or h<pool[k][0]:
                pool[k] = (h,'forest')
        if verbose and it%10==0:
            print(b,extra,it,len(keys),len(new),obj/UNIT,monotonic()-begin,flush=True)
        if not new or monotonic()-begin>=600:
            break
    best.update(seconds=monotonic()-begin,closed=not new,rounds=it+1,cuts=len(keys),
                remaining=len(new),lp=n+r.fun)
    return best


def control():
    from itertools import product
    gen = rng('dual',0)
    for _ in range(12):
        # Exact tiny transposition enumeration.
        options = [dict(),*({x:y,y:x} for x,y in combinations(range(4),2))]
        allmoves = list(product(options,repeat=3))
        def follows(moves,e):
            a,x,j,y = e
            for z in moves[a:j]:
                x = z.get(x,x)
            return x==y
        universe = [(a,x,j,y) for a,j in combinations(range(4),2) for x in range(4) for y in range(4)]
        edges = sorted(gen.sample(universe,14))
        truth = min(sum(not follows(m,e) for e in edges) for m in allmoves)
        assert solve(edges,1,True)['lower']<=truth
        valid = [e for e in universe if follows(allmoves[3],e)]
        assert solve(valid,1,True)['lower']==0


def main():
    start = monotonic()
    control()
    edges = sorted({canonical(e) for g in atlas() for e in g})
    results = {}
    for b,extra in [(1,False),(1,True),(2,False),(3,False)]:
        result = solve(edges,b,extra,True)
        results[str(b)+('+' if extra else '')] = result
        print({k:v for k,v in result.items() if k!='certificate'},flush=True)
        (OUT/'dual.json').write_text(json.dumps(dict(seconds=monotonic()-start,unit=UNIT,
          edges=edges,results=results),separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
