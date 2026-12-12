"""Find an exact complete subset by separating missed discrepancy graphs."""
from nodes import NODES,groups,OUT,t,np,perf_counter
from bound import cover
from scipy.optimize import milp,Bounds,LinearConstraint
from collections import Counter


def clean(clauses):
    # A clause contains a smaller retained clause iff some retained set
    # indexed by a member is a subset.
    bins=[[] for _ in NODES]
    kept=[]
    for c in sorted(set(clauses),key=lambda c:(len(c),sorted(c))):
        assert c
        if not any(d<=c for j in c for d in bins[j]):
            kept.append(c)
            bins[min(c)].append(c)
    return kept


def check(pairs,chosen):
    x=pairs[:,sorted(chosen)]
    a,b=x//27,x%27
    def nkeys(v):
        return 1+(np.diff(np.sort(v,axis=1),axis=1)!=0).sum(axis=1)
    return (nkeys(x)==nkeys(a))&(nkeys(x)==nkeys(b))


def extend(pair,chosen):
    f,g={},{}
    dropped=set()
    for i in sorted(chosen)+[j for j in range(len(NODES)) if j not in chosen]:
        a,b=divmod(int(pair[i]),27)
        if f.get(a,b)!=b or g.get(b,a)!=a:
            dropped.add(i)
        else:
            f[a],g[b]=b,a
    assert not chosen.intersection(dropped) and dropped
    return frozenset(dropped)


def packing(clauses):
    seen=set()
    used=[]
    for c in clauses:
        if seen.isdisjoint(c):
            seen.update(c)
            used.append(sorted(c))
    return used


def prove(clauses,k):
    # Can fewer than k hit all clauses? Exact branching on shortest clause.
    nodes=0
    def possible(cs,budget):
        nonlocal nodes
        nodes+=1
        if nodes>2000000:
            raise TimeoutError
        if budget<0 or len(packing(cs))>budget:
            return False
        if not cs:
            return True
        return any(possible([c for c in cs if x not in c],budget-1) for x in sorted(cs[0]))
    try:
        assert not possible(clauses,k-1)
        return True,nodes
    except TimeoutError:
        return False,nodes


def solve(pairs,w):
    start=perf_counter()
    ones=np.ones(len(NODES))
    covers=[frozenset(cover(p,ones).tolist()) for p in pairs]
    clauses=clean(covers)
    path=[]
    best=set(range(len(NODES)))
    calls=0
    proof=False
    for _ in range(100):
        A=np.zeros((len(clauses),len(NODES)))
        for i,c in enumerate(clauses):
            A[i,list(c)]=1
        budget=180-(perf_counter()-start)
        if budget<=0:
            break
        result=milp(ones,integrality=ones,bounds=Bounds(0,1),
                    constraints=LinearConstraint(A,1,np.inf),
                    options=dict(time_limit=budget,threads=1,mip_rel_gap=0))
        if not result.success:
            print(result.message)
            break
        s=set(np.flatnonzero(result.x>.5).tolist())
        assert all(c&s for c in clauses)
        missing=check(pairs,s)
        path.append([len(clauses),len(s),int(w[missing].sum())])
        if not missing.any():
            best=s
            proof,calls=prove(clauses,len(s))
            break
        clauses=clean(clauses+[extend(p,s) for p in pairs[missing]])
    assert not check(pairs,best).any()
    # Exhibit one genuine discrepancy graph per clause for independent checks.
    witnesses={}
    want=set(clauses)
    for i,c in enumerate(covers):
        if c in want:
            witnesses[c]=i
    for c in want-set(witnesses):
        other=sorted(set(range(len(NODES)))-c)
        witnesses[c]=int(np.flatnonzero(check(pairs,other))[0])
    for c,i in witnesses.items():
        subset=[int(v) for j,v in enumerate(pairs[i]) if j not in c]
        assert len(set(subset))==len(set(v//27 for v in subset))==len(set(v%27 for v in subset))
    return dict(order=sorted(best),cells=[NODES[j] for j in sorted(best)],path=path,
                clauses=[[sorted(c),witnesses[c]] for c in clauses],pack=packing(clauses),
                proof=proof,calls=calls,seconds=perf_counter()-start)


def main():
    start=perf_counter()
    a,b=groups('train'),groups('test')
    both=tuple(np.concatenate(x) for x in zip(a,b))
    results={}
    for name,(pairs,w) in zip(['train','test','both'],[a,b,both]):
        d=solve(pairs,w)
        d['miss_test']=int(b[1][check(b[0],d['order'])].sum())
        results[name]=d
        print(name,d['path'],d['proof'],len(d['pack']),d['miss_test'],flush=True)
    t.save(OUT/'minimal.json',dict(results=results,seconds=perf_counter()-start))


if __name__=='__main__':
    main()
