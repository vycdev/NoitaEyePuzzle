"""Follow-up 4: dual bounds on false copies. No plaintext or key variables.

One dual variable per clock contradiction. A component pays the maximum
overcharge across its partitions. All results are evaluated in integers.
"""
from collections import defaultdict, Counter
from itertools import combinations, product
import time
import csv
import warnings
import numpy as np
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import csc_matrix, hstack
from inputs726 import w, OUT, atlas, traces, eye, dump
from controls import patterns
from trim import union,repair

SCALE = 10**6
DEPTHS = [1,2,3,4,8,12,16,19,20,24,28,32]


def requirements(edge,d):
    (a,c),(b,u) = edge
    return tuple(tuple(sorted(((a,c-j),(b,u-j)))) for j in range(d+1))


def components(pairs):
    """For each component, cost and broken virtual edges of every partition."""
    costs = []
    ids = []
    defects = defaultdict(list)
    for i,cl in enumerate(w.classes(pairs)):
        edges = list(combinations(cl,2))
        for pat in list(patterns(len(cl)))[1:]:
            bad = [e for (a,b),e in zip(combinations(range(len(cl)),2),edges) if pat[a]!=pat[b]]
            for e in bad:
                defects[e].append(len(ids))
            costs.append([sum(e in pairs for e in bad),len(cl)-max(Counter(pat).values())])
            ids.append(i)
    return np.array(costs),np.array(ids),defects


def cycles(defects,d,mode,ranks,mod):
    """Enumerate short simple clock cycles, including loops and parallel edges."""
    by_clock = defaultdict(list)
    need = {}
    weight = {}
    for e in sorted(defects):
        a,b = e
        req = requirements(e,d)
        if not all(x in defects for x in req):
            continue
        need[e] = need[b,a] = req
        weight[e] = tuple(row[a]-row[b] for row in ranks)
        weight[b,a] = tuple(-x for x in weight[e])
        if mode=='C' or a[1]==b[1]:
            if all(x%mod for x in weight[e]):
                yield (e,),req
        else:
            by_clock[a[1]].append(e)
            by_clock[b[1]].append((b,a))

    def search(origin,here,used,path):
        for a,b in by_clock[here]:
            nxt = b[1]
            if nxt==origin:
                # Take one of two orientations. Reversal of the same edge cancels.
                if path[0] >= (b,a):
                    continue
                cycle = path+((a,b),)
                if all(sum(x)%mod for x in zip(*(weight[e] for e in cycle))):
                    yield cycle,tuple(sorted({q for e in cycle for q in need[e]}))
            elif len(path)<3 and nxt>origin and nxt not in used:
                yield from search(origin,nxt,used|{nxt},path+((a,b),))
    for root in sorted(by_clock):
        yield from search(root,root,{root},())


def dual(prepared,d,mode,ranks,mod):
    costs,ids,defects = prepared
    seen = set()
    indices = []
    pointers = [0]
    paths = []
    for path,req in cycles(defects,d,mode,ranks,mod):
        if req in seen:
            continue
        seen.add(req)
        indices.extend(sorted({j for e in req for j in defects[e]}))
        pointers.append(len(indices))
        paths.append(path)
    if not paths:
        return 0,[[],[]]
    A = csc_matrix((np.ones(len(indices)),indices,pointers),shape=(len(ids),len(paths)))
    beta = csc_matrix((-np.ones(len(ids)),(np.arange(len(ids)),ids)))
    M = hstack([A,beta],format='csc')
    objective = np.r_[-np.ones(len(paths)),np.ones(beta.shape[1])]
    out = []
    for c in costs.T:
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore',message='Unrecognized options',category=OptimizeWarning)
            fit = linprog(objective,A_ub=M,b_ub=c,method='highs',
                          options={'threads':1,'parallel':False,'time_limit':30})
        if not fit.success:
            raise RuntimeError(fit.message)
        out.append([(path,round(x*SCALE)) for path,x in zip(paths,fit.x) if x*SCALE>=0.5])
    return len(paths),out


def blocks(cl):
    if not cl:
        yield []
    else:
        a,*rest = cl
        for partition in blocks(rest):
            yield [{a}]+partition
            for i,g in enumerate(partition):
                yield partition[:i]+[g|{a}]+partition[i+1:]


def verify(pairs,ranks,d,mode,proof,index,primes):
    # Independent graph traversal. Directly evaluate the required equality of
    # every aligned endpoint in a partition, even if inferred through a path.
    graph = defaultdict(set)
    for a,b in pairs:
        graph[a].add(b)
        graph[b].add(a)
    label = {}
    groups = []
    for a in graph:
        if a in label:
            continue
        todo = [a]
        label[a] = len(groups)
        for v in todo:
            for u in graph[v]:
                if u not in label:
                    todo.append(u)
                    label[u] = label[a]
        groups.append(todo)
    demand = defaultdict(list)
    net = 0
    for path,x in proof:
        assert x>0 and isinstance(x,int)
        if mode=='T':
            assert Counter(a[1] for a,b in path)==Counter(b[1] for a,b in path)
        for y in ranks:
            assert any(sum((y[a]%p)-(y[b]%p) for a,b in path)%p for p in primes)
        local = defaultdict(set)
        for (a,c),(b,u) in path:
            for t in range(c-d,c+1):
                left,right = (a,t),(b,t+u-c)
                assert label[left]==label[right]
                local[label[left]].add((left,right))
        for i,edges in local.items():
            demand[i].append((x,edges))
        net += x
    for i,g in enumerate(groups):
        overcharge = 0
        for part in blocks(g):
            name = {a:n for n,row in enumerate(part) for a in row}
            charge = sum(x for x,edges in demand[i] if any(name[a]!=name[b] for a,b in edges))
            if index:
                cost = len(g)-max(map(len,part))
            else:
                cost = sum(name[a]!=name[b] for a in g for b in graph[a])//2
            overcharge = max(overcharge,charge-SCALE*cost)
        net -= overcharge
    return max(0,(net+SCALE-1)//SCALE)


def tiny():
    # Crossed two-panel schedules of length three. All k with k[0]=0 and
    # every binary permutation table. Compare to actual minimum defects.
    sites = list(product(range(2),range(3)))
    pairs = {((0,0),(1,1)),((0,1),(1,2)),((0,1),(1,0)),((0,2),(1,1)),((0,0),(0,2))}
    params = components(pairs)
    count = positive = 0
    for d,mode in product((0,1),'CT'):
        best = defaultdict(lambda:[99,99])
        for x in product((0,1),repeat=6):
            letters = dict(zip(sites,x))
            costs = [sum(letters[a]!=letters[b] for a,b in pairs),
                     sum(len(g)-max(Counter(letters[a] for a in g).values()) for g in w.classes(pairs))]
            for tail in product((0,1),repeat=2 if mode=='T' else 0):
                k = (0,*tail,0,0)
                for f in product((0,1),repeat=3 if d else 1):
                    y = tuple(letters[i,t]^k[t]^f[letters[i,t-1]+1 if t and d else 0] for i,t in sites)
                    best[y] = list(map(min,best[y],costs))
        for data,expected in best.items():
            rank = [dict(zip(sites,data))]
            _,proofs = dual(params,d,mode,rank,2)
            for i,proof in enumerate(proofs):
                value = verify(pairs,rank,d,mode,proof,i,[2])
                assert value<=expected[i]
                count += 1
                positive += value>0
    assert positive
    return count,positive


def main():
    t0 = time.monotonic()
    checks = tiny()
    print('tiny',checks,flush=True)
    m = eye()
    ranks = [{(a,t+z):v for a,row in enumerate(y) for t,v in enumerate(row)}
             for tag,z,y in traces(m)]
    # Independently reconstructed ranks for the prime check.
    from inputs726 import decks,separate,start
    alt = [{(a,t+start(rule)):v for a,row in enumerate(separate(dd,rule,m)) for t,v in enumerate(row)}
           for dd in decks().values() for rule in w.YRULES]
    out = []
    at = atlas()
    for name,pairs in [('H',union(at)),('repair',union(repair(at)))]:
        prepared = components(pairs)
        with (OUT/f'packing-{name}.tsv').open('w') as f:
            wr = csv.writer(f,delimiter='\t',lineterminator='\n')
            wr.writerow('mode d cost weight orientedComparisons'.split())
            for mode in 'TC':
                for d in DEPTHS+([34,40,42] if mode=='C' else []):
                    n,proofs = dual(prepared,d,mode,ranks,82)
                    bounds = []
                    for i,proof in enumerate(proofs):
                        bounds.append(verify(pairs,alt,d,mode,proof,i,(2,41)))
                        for path,x in proof:
                            wr.writerow((mode,d,i,x,' '.join(f'{a}.{u}-{b}.{v}' for (a,u),(b,v) in path)))
                    out.append([name,mode,d,n,*bounds])
                    print(out[-1],round(time.monotonic()-t0,2),flush=True)
    dump('errors.json',{'tiny':checks,'table':out,'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    main()
