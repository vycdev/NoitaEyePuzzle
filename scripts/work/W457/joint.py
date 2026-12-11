"""Minimum total substitutions after one free interval per leg."""
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter
from replay import physical
from screen import dump

def direct(b,m,w,starts):
    cost=0
    for i in range(m):
        left=[s[i] for s,p in zip(b,starts) if not p<=i<p+w]
        cost+=min((sum(x!=y for x in left) for y in set(left)),default=0)
    return cost

def solve(b,m,w):
    n=len(b)
    columns=[Counter(s[t] for s in b) for t in range(m)]
    highest=[max(c.values()) for c in columns]
    base=n*m-sum(highest)
    bound=base-w*n
    best=direct(b,m,w,[m-w]*n)
    solution=[m-w]*n
    assigned=[None]*n
    nodes=0
    class Limit(Exception):pass
    def search(remaining,score):
        nonlocal nodes,best,solution
        if score>=best:return
        if nodes>=2000000:raise Limit()
        nodes+=1
        if not remaining:
            best=score
            solution=assigned.copy()
            return
        maxima=[max(c.values()) for c in columns]
        unique=[sum(x==h for x in c.values())==1 for h,c in zip(maxima,columns)]
        pick=None
        for j in remaining:
            # Removing one observation reduces a column maximum iff it
            # carries the unique mode. Further losses are nonnegative.
            run=[0]
            for t in range(m):
                run.append(run[-1]+(unique[t] and columns[t][b[j][t]]==maxima[t]))
            options=sorted((run[p+w]-run[p],p) for p in range(m-w+1) if score+run[p+w]-run[p]<best)
            if not options:return
            priority=(options[0][0],-sum(x==options[0][0] for x,p in options))
            if pick is None or priority>pick[0]:pick=priority,j,options
        _,j,options=pick
        for delta,p in options:
            if score+delta>=best:break
            assigned[j]=p
            for t in range(p,p+w):columns[t][b[j][t]]-=1
            search([i for i in remaining if i!=j],score+delta)
            for t in range(p,p+w):columns[t][b[j][t]]+=1
            assigned[j]=None
    status='optimal'
    try:search(list(range(n)),bound)
    except Limit:status='capped'
    assert best==direct(b,m,w,solution)
    return dict(m=m,baseline=base,lower=max(0,bound),cost=best,starts=solution,nodes=nodes,status=status)

def main():
    start=perf_counter()
    rng=Random(45708)
    for _ in range(80):
        n=rng.randrange(2,5)
        m=rng.randrange(3,8)
        w=rng.randrange(1,m)
        b=[[rng.randrange(3) for _ in range(m)] for _ in range(n)]
        assert solve(b,m,w)['cost']==min(direct(b,m,w,p) for p in product(range(m-w+1),repeat=n))
    raw=physical()
    rows=[]
    for group in (list(raw),['E1','W1','E2'],['E4','W4','E5']):
        b=[raw[k] for k in group]
        for m in (48,min(map(len,b))):
            r=solve(b,m,8)
            print(group,r,flush=True)
            rows.append(dict(group=group,**r))
    dump('joint.json',rows)
    print('seconds',perf_counter()-start)
if __name__=='__main__':main()
