"""Hidden-clock arithmetic predicate; no visible-start collision scan."""
from itertools import combinations

DOMAINS = [(p,n) for p in (5,7,11,13) for n in range(2,p)] + [(101,83)]

def clock_runs(p,n):
    out=[]
    for b in range(1,p):
        inv=pow(b,-1,p)
        hidden={inv*z%p for z in range(n,p)}
        for a in sorted(hidden):
            if (a-1)%p in hidden:
                continue
            length=1
            while (a+length)%p in hidden:
                length+=1
            out.append([b,a,length,b*(a-1)%p,b*(a+length)%p])
    return sorted(out)

def interval_runs(p,n):
    h=p-n
    assert 0<h and 2*h<p
    out=[]
    for s in range(1,h):
        for r in range(s):
            length=1+(h-1-r)//s
            x=n+r-s; y=(n+r+length*s)%p
            out.append([s,pow(s,-1,p)*(x+s)%p,length,x,y])
            b=p-s
            out.append([b,pow(b,-1,p)*(y+b)%p,length,y,x])
    for b in range(h,p-h+1):
        for z in range(n,p):
            out.append([b,pow(b,-1,p)*z%p,1,z-b,z+b-p])
    return sorted(out)

def build(p,n):
    assert p in (5,7,11,13,101) and 2<=n<p
    runs=clock_runs(p,n)
    if 2*(p-n)<p:
        assert runs==interval_runs(p,n), 'INTERVAL_FORMULA_DISCREPANCY'
    maps=[[(x+b)%p for x in range(n)] for b in range(1,p)]
    hops=[[1]*n for _ in range(1,p)]
    buckets={}
    for b,a,length,x,y in runs:
        maps[b-1][x]=y; hops[b-1][x]=length+1
        buckets.setdefault((x,y),[]).append((b,length+1))
    pairs={(b,d):[] for b,d in combinations(range(1,p),2)}
    for (x,y),items in sorted(buckets.items()):
        direct=(y-x)%p
        participants=sorted(items+[(direct,1)])
        for (b,k),(d,l) in combinations(participants,2):
            pairs[b,d].append([x,y,k,l])
    return dict(p=p,n=n,runs=runs,maps=maps,hops=hops,
                pairs=[[b,d,sorted(w)] for (b,d),w in pairs.items()])
