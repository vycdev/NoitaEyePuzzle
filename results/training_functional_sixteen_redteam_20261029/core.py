"""Independent pull-action dependency and Cartesian class construction.
Actions and factors map sites to sites; factors in transcript order act on the
input right-to-left. Training words reset the initial deck for each body.
"""
from itertools import combinations
from math import factorial, prod

def action(n, factors, shuffle=None):
    out=list(range(n))
    for a,b in reversed(factors):
        out=[b if x==a else a if x==b else x for x in out]
    return tuple((shuffle or range(n))[x] for x in out)

def dependencies(n, readers, factors, words, shuffle):
    acts=[action(n, f, shuffle) for f in factors]
    queries=[set() for _ in acts]
    layers=[[set() for _ in f] for f in factors]
    initial=set(); visits=0
    for word in words:
        for t, letter in enumerate(word):
            q=readers[letter]
            for prev in reversed(word[:t]):
                queries[prev].add(q); visits+=1
                for j in reversed(range(len(factors[prev]))):
                    layers[prev][j].add(q)
                    a,b=factors[prev][j]
                    q=b if q==a else a if q==b else q
            initial.add(q)
    return initial, queries, layers, visits

def legal(n, readers, letter, factors, shuffle):
    if not all(a != b for a,b in factors): return False
    act=action(n,factors,shuffle)
    return all(act[r]!=readers[letter] for r in readers)

def construct(n, readers, factors, words, shuffle):
    initial,queries,layers,visits=dependencies(n,readers,factors,words,shuffle)
    banks=[]; selected=[]; free=[]
    for i, fs in enumerate(factors):
        free_i=[j for j,q in enumerate(layers[i]) if set(fs[j]).isdisjoint(q)]
        free.append(free_i)
        if not free_i:
            selected.append(None); banks.append([(action(n,fs,shuffle),tuple(fs))]); continue
        j=min(free_i,key=lambda x:(len(layers[i][x]),x)); selected.append(j)
        base=action(n,fs,shuffle); seen={}; outside=sorted(set(range(n))-layers[i][j])
        for pair in combinations(outside,2):
            trial=list(fs);trial[j]=pair
            if legal(n,readers,i,trial,shuffle):
                act=action(n,trial,shuffle)
                if all(act[q]==base[q] for q in queries[i]): seen.setdefault(act,tuple(trial))
        base=action(n,fs,shuffle)
        assert base in seen
        banks.append([(base,tuple(fs))]+[(a,f) for a,f in seen.items() if a!=base])
    return dict(initial=initial,queries=queries,layers=layers,visits=visits,free=free,selected=selected,banks=banks,count=factorial(n-len(initial))*prod(map(len,banks)))

def closure(n,readers,banks):
    common=[i for i,b in enumerate(banks) if len(b)==1]
    parent={r:None for r in readers}; queue=list(parent)
    for q in queue:
        for i in common:
            nxt=banks[i][0][0][q]
            if nxt not in parent: parent[nxt]=(q,i);queue.append(nxt)
    return common,parent

def equivalent(n, readers, deck1, acts1, deck2, acts2):
    # All-word equivalence via product graph of site pairs seeded at every reader.
    queue=[(r,r) for r in readers]; seen=set(queue)
    for x,y in queue:
        if deck1[x]!=deck2[y]: return False
        for a,b in zip(acts1,acts2):
            p=(a[x],b[y])
            if p not in seen:seen.add(p);queue.append(p)
    return True
