"""Independent fixed-coordinate pull-action class primitives, step 246."""
from itertools import combinations
from math import factorial, prod

def compose(p,q):
    return tuple(p[q[x]] for x in range(len(p)))

def trans(n,ab):
    p=list(range(n)); a,b=ab; p[a],p[b]=p[b],p[a]; return tuple(p)

def action(shuffle,factors):
    p=shuffle
    for f in factors: p=compose(p,trans(len(p),f))
    return p

def reverse_dependencies(words, readers, actions):
    n=len(actions[0]); I=set(); Q=[set() for _ in actions]
    for w in words:
        for t,a in enumerate(w):
            q=readers[a]
            for b in reversed(w[:t]):
                Q[b].add(q); q=actions[b][q]
            I.add(q)
    return I,Q

def prefix_dependencies(words, readers, actions):
    n=len(actions[0]); I=set(); Q=[set() for _ in actions]
    for w in words:
        prefixes=[tuple(range(n))]
        for a in w: prefixes.append(compose(prefixes[-1],actions[a]))
        for t,a in enumerate(w):
            I.add(prefixes[t][readers[a]])
            suffix=tuple(range(n))
            for i in range(t-1,-1,-1):
                Q[w[i]].add(suffix[readers[a]])
                suffix=compose(actions[w[i]],suffix)
    return I,Q

def factor_queries(shuffle,factors,Q):
    # action = shuffle o T0 o ... o Tm-1; input to Ti is later suffix.
    n=len(shuffle); out=[]
    for i in range(len(factors)):
        suffix=tuple(range(n))
        for f in factors[i+1:]: suffix=compose(suffix,trans(n,f))
        out.append({suffix[x] for x in Q})
    return out

def alternatives(shuffle,factors,Q,reader,readers):
    n=len(shuffle); layers=factor_queries(shuffle,factors,Q)
    free=[i for i,s in enumerate(layers) if n-len(s)>=2 and set(factors[i]).isdisjoint(s)]
    selected=min(free,key=lambda i:(len(layers[i]),i)) if free else None
    base=action(shuffle,factors); found={} if selected is not None else {base:tuple(factors)}
    if selected is not None:
        for pair in combinations(sorted(set(range(n))-layers[selected]),2):
            ff=list(factors); ff[selected]=pair; u=action(shuffle,ff)
            if all(u[r]!=reader for r in readers) and all(u[x]==base[x] for x in Q): found.setdefault(u,tuple(ff))
    assert base in found
    return layers,free,selected,found

def physical_count(n,I,choices):
    return factorial(n-len(I))*prod(map(len,choices))

def closure(readers,choices):
    singleton=[next(iter(c)) for c in choices if len(c)==1]
    seen=set(readers); frontier=list(readers)
    for q in frontier:
        for u in singleton:
            v=u[q]
            if v not in seen: seen.add(v); frontier.append(v)
    return seen
