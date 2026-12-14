"""Any common history-dependent translation on these alphabets."""
from collections import defaultdict, Counter
from itertools import product
from math import gcd
from shared import *

def nodes(Y):
    parts=[list(range(len(Y)))]
    for t in range(max(map(len,Y))):
        nxt=[]
        for ids in parts:
            split=defaultdict(list)
            for i in ids:
                if t<len(Y[i]):
                    split[Y[i][t]].append(i)
            if len(split)>1:
                yield (t,tuple((rank,tuple(group)) for rank,group in split.items()))
            nxt.extend(keep for keep in split.values() if len(keep)>1)
        parts=nxt

def other(Y):
    out=[]
    for i,row in enumerate(Y):
        for j in range(i):
            t=next((k for k,(a,b) in enumerate(zip(row,Y[j])) if a!=b),None)
            if t is None: continue
            group=[u[t] for u in Y if len(u)>t and u[:t]==row[:t]]
            out.append((t,tuple(sorted(set(group)))))
    return sorted(set(out))

def mask(shifts,m):
    return sum(1<<int(i) for i in shifts)

def witness(values,X,m):
    allowed=(1<<m)-1
    for v in values:
        allowed &= mask(((v-x)%m for x in X),m)
    return bool(allowed)

def direct(values,X,m):
    return any(all((v+k)%m in X for v in values) for k in range(m))

def length(vals,m):
    r=sorted(set(vals))
    return m+1-max(v-u for u,v in zip(r,r[1:]+[r[0]+m]))

def tiny():
    checks=0
    m=3
    for bits in range(1,1<<m):
        X=[i for i in range(m) if bits>>i&1]
        # All translations at root and at every possible length-1 history.
        # Enumerate reachable two-event rows jointly for one common function.
        reachable=set()
        for f in product(range(m),repeat=1+len(X)):
            support=[((u+f[0])%m,(v+f[i+1])%m) for i,u in enumerate(X) for v in X]
            reachable.update(product(support,repeat=3))
        for Y in product(product(range(m),repeat=2),repeat=3):
            assert (Y in reachable)==all(witness([v for v,_ in g],X,m) for t,g in nodes(Y))
            checks+=1
    return checks

def describe(Y,units):
    branches=list(nodes(Y))
    flat=[(t,tuple(sorted(rank for rank,_ in s))) for t,s in branches]
    assert sorted(flat)==other(Y)
    assert sum(len(s)-1 for _,s in branches)==8
    passes={}
    minima=[]
    for u in units:
        # Step u in the chart, so divide the observed ranks by u.
        inverse=pow(u,-1,82)
        mu=max(length([(v*inverse)%82 for v in vals],82) for t,vals in flat)
        assert all(direct(vals,{(u*j)%82 for j in range(mu)},82) for t,vals in flat)
        assert not all(direct(vals,{(u*j)%82 for j in range(mu-1)},82) for t,vals in flat)
        minima.append(mu)
    for law,basis in LAWS.items():
        failures=[]
        for u in units:
            X={(u*x)%82 for x in basis}
            ok=[witness(values,X,82) for t,values in flat]
            assert ok==[direct(values,X,82) for t,values in flat]
            if law.endswith('J'):
                assert all(ok)==(minima[units.index(u)]<=len(X))
            failures.append(next((i for i,v in enumerate(ok) if not v),None))
        passes[law]=dict(first_bad_node=failures[0],compatible_units=[u for u,k in zip(units,failures) if k is None],
                         failure_counts=dict(Counter(map(str,failures))))
    return dict(branches=branches,laws=passes,min_consecutive=minima)

if __name__=='__main__':
    start=limit()
    checks=tiny()
    units=[u for u in range(82) if gcd(u,82)==1]
    aliases={}
    for law,X in LAWS.items():
        shapes=Counter(min(tuple(sorted((u*(x-r))%82 for x in X)) for r in X) for u in units)
        aliases[law]=dict(classes=len(shapes),multiplicities=sorted(shapes.values()))
    q={tag:describe(Y,units) for tag,Y in eyes().items()}
    for tag,v in q.items():
        print(tag,[(law,row['first_bad_node'],len(row['compatible_units'])) for law,row in v['laws'].items()],
              min(v['min_consecutive']),v['min_consecutive'][0])
    save('forks',dict(tiny=checks,units=units,aliases=aliases,traces=q),start)
