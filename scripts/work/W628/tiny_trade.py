"""Brute-force the flexible assignment definition and its single-slot inequality."""
from bound import *
from audit import partitions

def brute(x,k):
    # Assign every observed rank of each panel independently, then count changes.
    choices=[]
    for s in x:
        vertices=sorted(set(s))
        options=[]
        for vals in product(range(k),repeat=len(vertices)):
            z=dict(zip(vertices,vals))
            if all(len(live)==len({z[v] for v in live})
                  for j in range(len(s)) for live in [set(s[:j+1])&set(s[j:])]):
                options.append(z)
        choices.append(options)
    return min(sum(len({p[v] for p in panel if v in p})>1 for v in set().union(*map(set,x)))
               for panel in product(*choices))

def possible(x,k,groups):
    static={v:i for i,c in enumerate(groups) for v in c}
    for s in x:
        g,_=events([s])
        if not any(all(z[v]!=z[w] for v in g for w in bits(g[v]))
                   for vals in product(range(k),repeat=len(set(s)-static.keys()))
                   for z in [{**static,**dict(zip(sorted(set(s)-static.keys()),vals))}]):
            return False
    return True

def check(x,k,rng):
    g,p=events(x)
    vs=list(g)
    n=len(vs)
    # Pad the rank universe to 83 using absent ranks with penalty equal to reward.
    w=[{v:rng.randrange(6) for v in set(s)} for s in x]
    penalties=[rng.randrange(6) if v in g else 4 for v in range(83)]
    d=dict(weights=w,scale=4,penalty=penalties,extra=k-max(p)[0],bonus=[1]*83)
    a,b,c=exact_bound(x,d)
    # Explicit search over one-slot subsets with and without fixed declarations.
    candidates=[]
    for s in x:
        candidates.append([set(q) for m in range(1<<n) for q in [[vs[i] for i in bits(m)]]
                           if set(q)<=set(s) and all(len(set(q)&set(s[:j+1])&set(s[j:]))<=1 for j in range(len(s)))])
    peak=max(sum(w[i][v] for i,row in enumerate(rows) for v in row)
             +sum(max(0,4-penalties[v]) for v in vs if all(v in row or v not in s for s,row in zip(x,rows)))
             for rows in product(*candidates))
    assert peak==c
    best=brute(x,k)
    opt=min(n-size(m) for m in range(1<<n) for groups in partitions([vs[i] for i in bits(m)])
            if len(groups)<=k and possible(x,k,groups))
    assert best==opt and best*b>=a
    return best
from itertools import product
def main():
    rng=seed('tiny_trade',0)
    words=[s for r in range(1,4) for s in product(range(3),repeat=r)]
    cases=list(itertools.combinations_with_replacement(words,2))
    cases+=[((0,1,0),(1,2,1),(2,0,2))]
    counts=Counter()
    for x in cases:
        g,p=events(x)
        last=None
        for k in range(max(p)[0],len(g)+1):
            r=check(x,k,rng)
            if last is not None:assert r<=max(0,last-1)
            last=r
            counts[r]+=1
    print(len(cases),counts)
    assert counts=={0:1807,1:1}

if __name__=='__main__':main()
