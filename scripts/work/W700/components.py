"""Card movement before first emission. No free key search."""
from itertools import combinations, product, permutations
from time import perf_counter
from tape import data, D, T, save, check_deal


def blocks(n,edges):
    c=list(range(n))
    for a,b in edges:
        p,q=c[a],c[b]
        if p!=q:
            c=[p if x==q else x for x in c]
    return c


def exhaustive():
    # All simple graphs on four slots, all orders of cards (including frame
    # preloads), both holds, arbitrary single-edge or empty move after each
    # emission, and arbitrary nonempty reader subsets up through length 4.
    trials=paths=0
    n=4
    edges=list(combinations(range(n),2))
    for use in product((0,1),repeat=len(edges)):
        moves=[e for e,u in zip(edges,use) if u]
        c=blocks(n,moves)
        for initial in permutations(range(n)):
            root={x:c[k] for k,x in enumerate(initial)}
            for first in (False,True):
                for readers in range(1,8):
                    active=[k for k in range(1,n) if readers>>(k-1)&1]
                    legal={c[k] for k in active}|{c[0]}
                    states={initial}
                    for _ in range(4):
                        new=set()
                        for d in states:
                            for r in active:
                                v=d[r]
                                assert root[v] in legal
                                for i,j in [(0,0)]+moves:
                                    a=list(d)
                                    if first:
                                        a[r],a[0]=a[0],a[r]
                                    if not first or (i and j):
                                        a[i],a[j]=a[j],a[i]
                                    if not first:
                                        z=a.index(v)
                                        a[0],a[z]=a[z],a[0]
                                    assert a[0]==v
                                    new.add(tuple(a))
                                    paths+=1
                        states=new
                    trials+=1
    return dict(graphs=64,cases=trials,transitions=paths)


def requested(lines,f,h):
    used=set()
    for line in lines:
        deck=list(D)
        if h:
            k=deck.index(line[f-1])
            deck[k],deck[0]=deck[0],deck[k]
        used.update(deck.index(v) for v in set(line[f:]))
    return sorted(used)


if __name__=='__main__':
    start=perf_counter()
    check_deal()
    counts=exhaustive()
    print(counts,flush=True)
    lines=data()
    cover={str(f)+','+str(h):requested(lines,f,h) for f,h in product((1,3),(0,1))}
    nontrivial=[(i,j) for i,j in T if i!=j]
    # Every edge from i points down to a smaller index, no i repeated.
    assert len(set(i for i,j in nontrivial))==len(nontrivial)
    assert all(i>j for i,j in nontrivial)
    assert 83-len(set(blocks(83,T)))==len(nontrivial)
    for k,v in cover.items():
        print(k,'missing',sorted(set(range(83))-set(v)))
    summary={}
    for t_first in (0,1):
        active=[(i,j) for i,j in nontrivial if not t_first or j]
        by_length={}
        for n in range(1,83):
            vals=[]
            for lo in range(83-n):
                e=[(i,j) for i,j in T[lo:lo+n] if i!=j and (not t_first or j)]
                b=blocks(83,e)
                bound=min(len({b[x] for x in v}-{b[0]}) for v in cover.values())
                vals.append(bound)
            by_length[n]=[min(vals),max(vals),sum(z>37 for z in vals)]
        b=blocks(83,active)
        summary[t_first]=dict(edges=len(active),blocks=[b.count(x) for x in sorted(set(b))],
                              lengths=by_length,excluded_intervals=sum(v[2] for v in by_length.values()))
        print(t_first,len(active),summary[t_first]['blocks'],summary[t_first]['excluded_intervals'])
    save('components.json',dict(coverage=cover,controls=counts,summary=summary,seconds=perf_counter()-start))
