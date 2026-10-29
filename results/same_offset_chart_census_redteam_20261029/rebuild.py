#!/usr/bin/env python3
"""Step 217 independent primitives. Half-open intervals; offset j-position minus i-position."""
from itertools import combinations, permutations, product

def compatible(arrows):
    f, r = {}, {}
    for x,y in arrows:
        if (x in f and f[x] != y) or (y in r and r[y] != x): return False
        f[x]=y; r[y]=x
    return True

def scan(a,b,cut_a=0,cut_b=0):
    """Maximal bijective intervals on every diagonal, with both starts beyond cuts."""
    out=[]
    for d in range(cut_b-len(a)+1, len(b)-cut_a):
        lo=max(cut_a,cut_b-d); hi=min(len(a),len(b)-d)
        for l in range(lo,hi):
            f={}; inv={}; r=l
            while r<hi:
                x,y=a[r],b[r+d]
                if (x in f and f[x]!=y) or (y in inv and inv[y]!=x): break
                f[x]=y; inv[y]=x; r+=1
            if l>lo and compatible(list(f.items())+[(a[l-1],b[l-1+d])]): continue
            length=r-l
            if length>=24 and length-len(f)>=3 and 4*sum(a[k]==b[k+d] for k in range(l,r))<=length:
                out.append((d,l,r))
    return out

def cuts(messages):
    result=[]
    for i,a in enumerate(messages):
        best=0
        for b in messages[:i]:
            n=0
            for x,y in zip(a,b):
                if x!=y: break
                n+=1
            best=max(best,n)
        result.append(best)
    return result

def event(m,n):
    common=m.keys() & n.keys()
    agree={x for x in common if m[x]==n[x]}
    disagree={x for x in common if m[x]!=n[x]}
    inverse=any(x!=z and y==w for x,y in m.items() for z,w in n.items())
    return len(agree)>=2 and bool(disagree), agree, disagree, inverse

def partitions(n):
    def recur(a):
        if len(a)==n:
            yield a;return
        for v in range(max(a,default=-1)+2): yield from recur(a+[v])
    yield from recur([])

def checks():
    count=0
    for n in range(1,5):
        maps=[]
        for k in range(n+1):
            for domain in combinations(range(n),k):
                for values in permutations(range(n),k): maps.append(tuple(zip(domain,values)))
        for a in maps:
            for b in maps:
                union=set(a)|set(b)
                independent=(len({x for x,y in union})==len(union)==len({y for x,y in union}))
                assert compatible(a+b)==independent
                if independent: assert any(all(p[x]==y for x,y in union) for p in permutations(range(n)))
                count+=1
    graphs=0
    for n in range(1,5):
        edges=list(combinations(range(n),2))
        for bits in range(1<<len(edges)):
            E={e for k,e in enumerate(edges) if bits>>k&1}
            valid=[p for p in partitions(n) if all(p[i]!=p[j] for i,j in E)]
            chrom=min(max(p)+1 for p in valid)
            # independently brute-force named colors
            assert chrom==next(k for k in range(1,n+1) if any(all(c[i]!=c[j] for i,j in E) for c in product(range(k),repeat=n)))
            graphs+=1
    assert event({0:2,1:3,2:4},{0:2,1:3,2:5})[0]
    assert not event({0:2},{1:2})[0] and event({0:2},{1:2})[3]
    assert compatible([(0,1),(0,1)]) and compatible([(0,0),(1,1)])
    return {'partial_injection_pairs':count,'labelled_graphs':graphs}
if __name__=='__main__': print(checks())

def direct(a,b,ca=0,cb=0):
    # Enumeration of all intervals; maximality tested by literal adjacent extension.
    out=[]
    for d in range(cb-len(a)+1,len(b)-ca):
        lo=max(ca,cb-d);hi=min(len(a),len(b)-d)
        for l in range(lo,hi-23):
            for r in range(l+24,hi+1):
                pairs=[(a[t],b[t+d]) for t in range(l,r)]
                if not compatible(pairs): break
                if l>lo and compatible(pairs+[(a[l-1],b[l-1+d])]): continue
                if r<hi and compatible(pairs+[(a[r],b[r+d])]): continue
                if r-l-len(set(a[l:r]))<3: continue
                if 4*sum(x==y for x,y in pairs)>r-l: continue
                out.append((d,l,r))
    return out

def detector_fixture():
    a=[i%4 for i in range(64)]
    b=[(10,11,12 if i<32 else 14,13)[i%4] for i in range(64)]
    c=[(10,11,12,13)[i%4] for i in range(64)]
    assert all(x!=y for q in (a,b,c) for x,y in zip(q,q[1:]))
    def count(q):
        hits=scan(a,q)
        assert hits==direct(a,q)
        groups={}
        for d,l,r in hits: groups.setdefault(d,[]).append(dict(zip(a[l:r],q[l+d:r+d])))
        return sum(event(x,y)[0] for g in groups.values() for x,y in combinations(g,2))
    positive,negative=count(b),count(c)
    assert positive>0 and negative==0
    return positive,negative
