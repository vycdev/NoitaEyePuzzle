"""Counts necessary for arbitrary gaps and arbitrary order."""
from source import *
from itertools import permutations, product, combinations
from functools import lru_cache

def demand(a,b):
    return tuple(sorted(((a.count(c),b.count(c)) for c in set(a+b)),reverse=True))

def matching(dom):
    owner={}
    def take(i,seen):
        for j in dom[i]:
            if j in seen:continue
            seen.add(j)
            if j not in owner or take(owner[j],seen):
                owner[j]=i
                return True
        return False
    return all(take(i,set()) for i in sorted(range(len(dom)),key=lambda i:len(dom[i])))

def hall(ds,rs):
    # A largest obstruction contains entire types with identical neighborhoods.
    # Enumerate distinct unions, retaining greatest enclosed demand.
    h={0:0}
    for (a,b),m in Counter(ds).items():
        mask=sum(1<<j for j,(u,v) in enumerate(rs) if u>=a and v>=b)
        if not mask:return False,False
        for z,c in list(h.items()):
            w=z|mask
            h[w]=max(h.get(w,0),c+m)
    return True,all(bin(k).count('1')>=v for k,v in h.items())

def caps(ds,rs):
    dom=[[j for j,(u,v) in enumerate(rs) if a<=u and b<=v] for a,b in ds]
    return all(dom),matching(dom)

def controls():
    for k in range(1,151):
        r=rng('capacity',k)
        a,b=[''.join(r.choices('ABCD',k=5)) for _ in range(2)]
        x,y=[r.choices(range(5),k=7) for _ in range(2)]
        ds=demand(a,b)
        rs=[(x.count(j),y.count(j)) for j in range(5)]
        def valid(f):
            return all(u<=rs[j][0] and v<=rs[j][1] for (u,v),j in zip(ds,f))
        assert hall(ds,rs)==caps(ds,rs)==(any(map(valid,product(range(5),repeat=len(ds)))),any(map(valid,permutations(range(5),len(ds)))))
    for k in range(1,25):
        r=rng('Cplant',k)
        a,b=[''.join(r.choices('ABCDEFG',k=21)) for _ in range(2)]
        x,y=[[ord(c)-65 for c in t]+r.choices(range(10),k=4) for t in (a,b)]
        ds=demand(a,b)
        rs=[(x.count(j),y.count(j)) for j in range(10)]
        assert hall(ds,rs)==caps(ds,rs)==(True,True)

def run():
    t0=time.perf_counter()
    controls()
    arms,lines,_,_=roster()
    seq=encode(lines)
    X=physical()[0]
    rs={(p,q):[(X[p].count(c),X[q].count(c)) for c in range(83)] for p,q in permutations(range(9),2)}
    @lru_cache(None)
    def test(ds,p,q):
        r=rs[p,q]
        u=all(any(a<=m and b<=n for m,n in r) for a,b in ds)
        if not u:
            # Independent capacity frontier from suffix maxima.
            assert any(max((n for m,n in r if m>=a),default=-1)<b for a,b in ds)
            return 0
        y=caps(ds,r)
        assert y==hall(ds,r) and y[0]
        return 2 if y[1] else 1
    out={}
    for arm,ps in arms.items():
        out[arm]={}
        for n in (1,2):
            h=Counter();seen=[set() for _ in range(3)]
            for i,j in ps:
                a,b=[''.join(seq[k][:n]) for k in (i,j)]
                ds=demand(a,b)
                for p,q in rs:
                    k=test(ds,p,q)
                    h[k]+=1
                    seen[k].add((i,j))
            out[arm][n]=dict(counts=h,pair_counts=[len(s) for s in seen],anyPairs=len(seen[1]|seen[2]))
            print(arm,n,out[arm][n],flush=True)
    out['seconds']=time.perf_counter()-t0
    save('capacity',out)
if __name__=='__main__':run()
