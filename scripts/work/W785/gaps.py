"""One changed letter can change the relative chart by at most two swaps."""
from collections import Counter
from itertools import permutations, combinations
import time
from functools import lru_cache

from inputs import E, RE, V, W, rng_for, runs, save
from surgery import EDGES, components, obligations, minimum, verify_minimum, verify_runs


def allowed(f,g,hole,n):
    # g = delta . f on full maps. For a common source, delta has a required
    # arrow. Any other image of f must avoid the entire image of partial g.
    # An unassigned source in both has a choice of two or more unused images.
    both = f.keys() & g.keys()
    fixed = {f[i]:g[i] for i in both}
    img_f,img_g = set(f.values()),set(g.values())
    x,y = hole
    if f.get(x)==y:
        return None
    assert len(f.keys() | g.keys()) <= n-2
    table=[]
    for i in range(n):
        if i in fixed:
            line={fixed[i]}
        elif i in img_f:
            line=set(range(n))-img_g
        else:
            line=set(range(n))-set(fixed.values())
        if i==y and x in g:
            line.discard(g[x])
        table.append(line)
    return table


def distance(table):
    # Search all possible images v of one violated row b. Fixing b -> v
    # by a swap leaves at most one more swap, on rows other than b.
    if table is None:
        return 3
    n=len(table)
    bad=[i for i in range(n) if i not in table[i]]
    if not bad:
        return 0
    if len(bad)>4:
        return 3
    b=bad[0]
    best=3
    for v in table[b]:
        state=list(range(n))
        state[b],state[v]=v,b
        rem=[i for i in range(n) if state[i] not in table[i]]
        if not rem:
            return 1
        if len(rem)>2:
            continue
        i=rem[0]
        for j in (rem[1:] if len(rem)>1 else range(n)):
            if j not in (b,i) and state[j] in table[i] and state[i] in table[j]:
                best=2
                break
    return best


def exhaustive(f,g,hole,n):
    # Independent route uses *source* relabelling g = f . mu. Try every
    # possible support containing the sources already forced to move.
    # Identity, one swap, either 3-cycle, or two disjoint swaps exhaust length <=2.
    x,y=hole
    if f.get(x)==y:
        return 3
    inv={y:x for x,y in f.items()}
    def fits(i,j):
        if i not in g:
            return True
        if j==x and g[i]==y:
            return False
        if g[i] in inv:
            return j==inv[g[i]]
        return j not in f
    forced=[i for i in range(n) if not fits(i,i)]
    if not forced:
        return 0
    free=set(range(n))-set(forced)
    for k in (2,3,4):
        if len(forced)>k:
            continue
        for extra in combinations(free,k-len(forced)):
            block=forced+list(extra)
            a,b=block[:2]
            if k==2:
                if fits(a,b) and fits(b,a):
                    return 1
            elif k==3:
                c=block[2]
                if (fits(a,b) and fits(b,c) and fits(c,a)) or (fits(a,c) and fits(c,b) and fits(b,a)):
                    return 2
            else:
                for j in block[1:]:
                    if fits(a,j) and fits(j,a):
                        u,v=[i for i in block if i not in (j,a)]
                        if fits(u,v) and fits(v,u):
                            return 2
    return 3


def tiny():
    rng=rng_for("tiny-gap")
    n=5
    perms=list(permutations(range(n)))
    def complete(m):
        return [s for s in perms if all(s[i]==v for i,v in m.items())]
    def d(x,y):
        a=list(x)
        swaps=0
        for i,v in enumerate(y):
            if a[i]!=v:
                j=a.index(v)
                a[i],a[j]=a[j],a[i]
                swaps+=1
        return min(3,swaps)
    hist=Counter()
    for _ in range(500):
        f,g=[dict(zip(rng.sample(range(n),rng.randint(1,3)),rng.choice(perms))) for _ in range(2)]
        if len(f.keys()|g.keys())>3:
            continue
        x,y=rng.randrange(n),rng.randrange(n)
        expected=min((d(a,b) for a in complete(f) if a[x]!=y for b in complete(g)),default=3)
        assert distance(allowed(f,g,(x,y),n))==expected==exhaustive(f,g,(x,y),n)
        hist[expected]+=1
    # Dense constraints with no solutions at radius two.
    f = dict(enumerate(range(4)))
    g = {0:1,1:2,2:3,3:0}
    assert distance(allowed(f,g,(4,2),6)) == exhaustive(f,g,(4,2),6)==3
    return hist


def nc():
    hist=Counter()
    for law in ("NC50","NC100"):
        rng=rng_for("nc-gap",law)
        for _ in range(200):
            alpha=27
            key=V.make_key(law,alpha,rng)
            t=rng.choices(range(alpha),k=65)
            t2=t[:]
            t2[32]=(t2[32]+rng.randrange(1,alpha))%alpha
            a,b=[V.encode(law,key,s,rng.sample(W.D,83),W.D,None)[0] for s in (t,t2)]
            f=dict(zip(a[:32],b[:32]))
            g=dict(zip(a[33:],b[33:]))
            hole=(a[32],b[32])
            d=distance(allowed(f,g,hole,83))
            assert d<=2
            hist[d]+=1
    return hist


@lru_cache(maxsize=None)
def test(p,a,q,b,left,right):
    u,v=E[p],E[q]
    f=dict(zip(u[a-left:a],v[b-left:b]))
    g=dict(zip(u[a+1:a+1+right],v[b+1:b+1+right]))
    hole=(u[a],v[b])
    d=distance(allowed(f,g,hole,83))
    assert d==exhaustive(f,g,hole,83)
    return d


def analyze(cut):
    groups=set(components(e for e in EDGES-cut if e[0]>=4).values())
    shifted={(p,a,q,b) for group in groups for (p,a),(q,b) in combinations(sorted(group),2) if p!=q and a!=b}
    gaps=[]
    for p,a,q,b,n in runs(shifted):
        x,y=a+n,b+n
        right=0
        while (p,x+1+right,q,y+1+right) in shifted:
            right+=1
        if right:
            e=(p,x,q,y)
            # If the missing pair is implied by full P but not a direct
            # deletion, restore it and explicitly test whether this is fatal.
            if e not in cut:
                comps=components((EDGES-cut)|{e})
                if not any(d[2:] in comps.get(d[:2],()) for d in cut):
                    continue
            d=test(p,x,q,y,n,right)
            gaps.append(dict(edge=e,left=n,right=right,d=d))
    return gaps


def main():
    start=time.perf_counter()
    report={"tiny":tiny(),"nc":nc()}
    print(report)
    needs,parts,active=obligations()
    for tag,required in (("free",frozenset()),("keep_R",RE)):
        cost,cuts=minimum(needs,parts,active,required)
        independent,nvisited=verify_minimum(needs,active,cost,required)
        assert cuts==independent
        data=[]
        print(tag,cost,len(cuts),nvisited)
        for cut in sorted(cuts,key=sorted):
            verify_runs(cut,needs)
            gaps=analyze(cut)
            print([(s["edge"],s["left"],s["right"],s["d"]) for s in gaps])
            data.append(dict(remove=sorted(cut),gaps=gaps,passes=all(g["d"]<=2 for g in gaps)))
        report[tag]=dict(cost=cost,cuts=data,visited=nvisited)
    print("seconds",time.perf_counter()-start)
    save("gaps.json",report)


if __name__=="__main__":
    main()
