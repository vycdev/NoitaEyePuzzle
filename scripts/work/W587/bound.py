"""Corpus-free distinct sign and forced predecessor certificates."""
from math import isqrt
from time import perf_counter
from common import *


def graph(y):
    incoming={v:set() for v in y}
    for a,b in zip(y,y[1:]):
        incoming[b].add(a)
    edges=set()
    for v,p in incoming.items():
        if len(p)<=1:
            for a in p or set(y)-{v}:
                edges.add(tuple(sorted((v,a))))
    return edges


def reduce_graph(edges):
    # Removing a leaf with its only neighbor loses at most one pair.
    # Return either an exact odd-component certificate or a split proof.
    if not edges:return [],[]
    adj={}
    for a,b in edges:
        adj.setdefault(a,set()).add(b)
        adj.setdefault(b,set()).add(a)
    a=min(adj,key=lambda v:(len(adj[v]),v))
    if len(adj[a])==1:
        b=next(iter(adj[a]))
        tail,proof=reduce_graph({e for e in edges if a not in e and b not in e})
        return [(a,b)]+tail,[b]+proof
    if max(map(len,adj.values()))==2:
        cycle=[a]
        prev=None
        while True:
            nxt=min(adj[cycle[-1]]-{prev})
            if nxt==a:break
            prev=cycle[-1]
            cycle.append(nxt)
        tail,proof=reduce_graph({e for e in edges if e[0] not in cycle})
        return list(zip(cycle[::2],cycle[1::2]))+tail,[cycle]+proof
    # The only extra edges beyond the pseudoforest are from y[0] as
    # a free crop-start flag. Split on this vertex in matching().
    raise AssertionError('unhandled graph')


def matching(y):
    edges=graph(y)
    if y.count(y[0])>1:
        return reduce_graph(edges)
    v=y[0]
    pairs,proof=reduce_graph({e for e in edges if v not in e})
    free=sorted(set(y)-{v}-{a for e in pairs for a in e})
    if free:return [(v,free[0])]+pairs,[v]+proof
    return pairs,[sorted(set(y))]


def check(y,pairs,proof):
    # Independent allowed edge generation and partition capacity.
    vertices=set(y)
    edges={tuple(sorted((b,f))) for f in vertices for b in vertices-{f}
           if all(y[j-1]==b for j in range(1,len(y)) if y[j]==f)}
    assert len({a for e in pairs for a in e})==2*len(pairs)
    assert all(tuple(sorted(e)) in edges for e in pairs)
    capacity=0
    for part in proof:
        if isinstance(part,int):
            edges={e for e in edges if part not in e}
            capacity+=1
        else:
            assert len(part)==len(set(part))
            edges={e for e in edges if not all(a in part for a in e)}
            capacity+=len(part)//2
    assert capacity==len(pairs) and not edges


def bound(y,verify=False):
    pairs,proof=matching(y)
    q=(isqrt(8*len(y)+1)-1)//2
    d=len(set(y))
    if verify:
        check(y,pairs,proof)
        assert sum(range(1,q+1))<=len(y)<sum(range(1,q+2))
        return dict(D=d,q=q,P=len(pairs),bound=d-q-len(pairs),pairs=pairs,proof=proof)
    return d-q-len(pairs)


if __name__=='__main__':
    t=perf_counter()
    packet,_=eyes()
    records=[]
    for panel,y in zip(PANELS,packet):
        full=bound(y,True)
        best={}
        for width in range(21,len(y)+1):
            values=[bound(y[i:i+width]) for i in range(len(y)-width+1)]
            for limit in [20,28,30]:
                if limit not in best and max(values)>limit:
                    i=next(i for i,v in enumerate(values) if v>limit)
                    best[limit]=[i,i+width,bound(y[i:i+width],True)]
        print(panel,full['D'],full['q'],full['P'],full['bound'],{k:v[:2] for k,v in best.items()},flush=True)
        records.append(dict(panel=panel,full=full,shortest=best))
    dump('bound.json',dict(records=records,seconds=perf_counter()-t))
