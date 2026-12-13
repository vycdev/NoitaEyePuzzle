"""LIS certificates, structural extrema, independent join tests."""
from conditional import *
from itertools import product

def certify(order):
    chains = []
    paths = {}
    for k in order:
        i = next((i for i,c in enumerate(chains) if c[-1]>k),len(chains))
        paths[k] = (paths[chains[i-1][-1]] if i else [])+[k]
        if i==len(chains):
            chains.append([])
        chains[i].append(k)
    path = paths[chains[-1][-1]] if chains else []
    assert len(path)==len(chains)
    assert sorted(path)==path and [x for x in order if x in path]==path
    assert all(c==sorted(c,reverse=True) and c==[x for x in order if x in c] for c in chains)
    assert sorted(sum(chains,[]))==list(range(len(order)))
    return dict(order=order,increasing=path,decreasing=chains)

def largest(rel):
    n = len(rel)
    tries = 0
    for d in range(n+1):
        for deleted in combinations(range(n),d):
            tries += 1
            assert tries<=500000
            keep = [i for i in range(n) if i not in deleted][::-1]
            other = list(deleted)
            ans = []
            for t in range(n):
                if keep and rel[keep[-1]]<=t:
                    ans.append(keep.pop())
                else:
                    k = next((k for k in other if rel[k]<=t),None)
                    if k is None:
                        break
                    ans.append(k)
                    other.remove(k)
            if len(ans)==n:
                w = certify(ans)
                assert len(w['increasing'])==n-d
                return dict(witness=w,trials=tries)

def smallest(rel):
    n = len(rel)
    lower = t = nodes = 0
    while t<n:
        lower += 1
        t = 1+max(i for i,s in enumerate(rel) if s<=t)
    # Construct k descending chains, deriving necessary earliest
    # positions under the precedence constraints of each chain.
    def place(i,tails,tasks):
        nonlocal nodes
        nodes += 1
        assert nodes<=500000
        if i<0:
            return [k for t,k in sorted(tasks)]
        seen = set()
        for j,t in sorted(enumerate(tails),key=lambda a:-a[1]):
            if t in seen:
                continue
            seen.add(t)
            r = max(t+1,rel[i])
            new = tasks+[(r,i)]
            if any(u>i+l for l,(u,_) in enumerate(sorted(new))):
                continue
            z = place(i-1,tails[:j]+[r]+tails[j+1:],new)
            if z is not None:
                return z
    for k in range(lower,n+1):
        order = place(n-1,[-1]*k,[])
        if order is not None:
            assert all(rel[v]<=j for j,v in enumerate(order))
            w = certify(order)
            assert len(w['increasing'])==k
            return dict(witness=w,prefix_bound=lower,nodes=nodes)

def tiny():
    cases = joins = 0
    for n in range(1,7):
        for rel in product(range(min(n,3)),repeat=n):
            orders = [u for u in permutations(range(n)) if all(rel[k]<=j for j,k in enumerate(u))]
            if not orders:
                continue
            lengths = [len(certify(u)['increasing']) for u in orders]
            assert min(lengths)==len(smallest(rel)['witness']['increasing'])
            assert max(lengths)==len(largest(rel)['witness']['increasing'])
            cases += 1
    for size in range(3,9):
        for m in product(range(3),repeat=size+1):
            if not clean(m):
                continue
            rel,ban = framing(m,0,size)
            if ban<0:
                continue
            poly,_ = law(rel,ban)
            assert poly==brute(list(m),0,size) and sum(poly)==volume(rel,ban)
            joins += 1
    return cases,joins

def main():
    start = time.perf_counter()
    x,_,spans = setup()
    out = dict(tiny=tiny(),spans=[])
    rels = []
    for p,l,h in spans:
        m = x[p][l:h]
        v = visits(m)
        order = sorted(range(len(v)),key=lambda i:list(v.values())[i][-1])
        rel,ban = framing(x[p],l,h)
        assert ban<0
        rels.append(rel)
        witness = certify(order)
        assert len(v)-len(witness['increasing'])==count(m)[5]
        rec = dict(panel=NAMES[p],start=l,eye=witness,small=smallest(rel),large=largest(rel))
        for key in ['small','large']:
            trial = x[p].copy()
            for s,i in zip(sorted(q[-1] for q in v.values()),rec[key]['witness']['order']):
                trial[l+s] = list(v)[i]
            w = visits(trial[l:h])
            assert clean(trial) and all(v[k][:-1]==w[k][:-1] for k in v)
        out['spans'].append(rec)
    vals = []
    for case in range(9999):
        r = rng('lis',case)
        d = 0
        for rel in rels:
            left = list(range(len(rel)))
            order = []
            while left:
                k = r.choice([i for i in left if rel[i]<=len(order)])
                left.remove(k)
                order.append(k)
            d += len(rel)-len(certify(order)['increasing'])
        vals.append(d)
    out.update(mc=summary(vals),seconds=time.perf_counter()-start)
    print(out['tiny'],out['mc'],out['seconds'])
    (OUT/'deletions.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
