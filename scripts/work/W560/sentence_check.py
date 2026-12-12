"""CSV-only split replay. Project shared positions then compare pairs directly."""
import itertools as it
import json
from functools import lru_cache
from time import monotonic
from replay import OUT, read, routes


@lru_cache(None)
def segments(panel,word):
    tests = [(i,j,word[i]==word[j]) for i,j in it.combinations(range(len(word)),2)]
    a = wire[panel]
    return [tuple(a[s:s+len(word)]) for s in range(len(a)-len(word)+1)
            if all((a[s+i]==a[s+j])==same for i,j,same in tests)]


@lru_cache(maxsize=2048)
def project(panel,word,indices):
    table = {}
    for y in segments(panel,word):
        table.setdefault(tuple(y[i] for i in indices),[]).append(y)
    return table


def replay(panels,parts):
    free = list(zip(panels,parts))
    if any(not segments(p,w) for p,w in free):
        return 0
    prefix = ''
    steps = []
    while free:
        p,w = min(free,key=lambda z:(
            len(segments(*z))/(70**len(set(z[1]).intersection(prefix))),-len(z[1])))
        free.remove((p,w))
        new = tuple(j for j,c in enumerate(w) if c in prefix)
        old = tuple(prefix.index(w[j]) for j in new)
        unique = tuple(j for j,c in enumerate(w) if c not in prefix)
        steps.append((project(p,w,new),old,unique))
        prefix += w
    def visit(k,x):
        if k==6:
            return 1
        table,old,unique = steps[k]
        n = 0
        for y in table.get(tuple(x[j] for j in old),()):
            if all(y[j] not in x for j in unique):
                n += visit(k+1,x+y)
        return n
    return visit(0,())


if __name__=='__main__':
    start = monotonic()
    wire = read()
    ref = json.loads((OUT/'sentence.json').read_text())
    for form in ('AL','ALl'):
        t = 'PLEASEJUSTTAKEUS'+form+'HOME'
        options = [j for j in range(1,len(t)) if j!=10]
        for ps,case in zip(routes(),ref[form]):
            assert list(ps)==[list(wire)[j] for j in case['ps']]
            hits = {}
            for free in it.combinations(options,4):
                cuts = [0]+sorted(free+(10,))+[len(t)]
                parts = [t[i:j] for i,j in zip(cuts,cuts[1:])]
                n = replay(ps,parts)
                if n:
                    hits[' '.join(parts)] = n
            assert hits==case['counts']
            print(form,ps,len(hits),monotonic()-start,flush=True)
