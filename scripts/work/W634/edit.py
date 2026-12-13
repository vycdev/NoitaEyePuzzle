"""Sharp edit distances using occurrence costs, tight internal sets and legal witnesses."""
import itertools
import json
import time
from collections import Counter
from bank import graph, color, complete
from check import read_csv, OUT, recount
from run import save
from tight import tight
from search_edits import find


def independent_sets(packet,t,k):
    # Enumerate singles first. Every repeated internal edge costs at least
    # two and cannot improve the independent one-per-endpoint external price.
    d,counts = recount(packet,t)
    h = {x:d[x]-k for x in range(83) if d[x]>k}
    singles = [e for e,w in counts.items() if w==1 and e <= h.keys()]
    doubles = [e for e,w in counts.items() if w==2 and e <= h.keys()]
    base = sum(h.values())
    best = base
    sets = []
    for n in range(len(singles)+1):
        for chosen in itertools.combinations(singles,n):
            c = Counter(x for e in chosen for x in e)
            cost = n + sum(max(0,h[x]-c[x]) for x in h)
            if cost < best:
                best = cost
                sets = []
            if cost == best:
                sets.append((chosen,c))
    full = []
    for chosen,c in sets:
        for n in range(len(doubles)+1):
            for extra in itertools.combinations(doubles,n):
                count = Counter(x for e in extra for x in e)
                if all(count[v] <= h[v]-c[v] for v in count):
                    full.append(frozenset(chosen+extra))
    return best,full


def no_pairing(packet,t,k,chosen):
    # At exact cost, non-forced occurrences must be unique external edges
    # using only the remaining per-vertex quotas. Process one adjacent pair
    # at a time by either erasing or leaving its first transition.
    d,g = recount(packet,t)
    h = {v for v,x in enumerate(d) if x>k}
    quota = {v:max(0,d[v]-k-sum(v in e for e in chosen)) for v in h}
    def access(e):
        if e in chosen:
            return -1
        if g[e]==1 and len(e&h)==1:
            return next(iter(e&h))
        return -2
    # DP states contain external quotas spent. Retain only pairs with a
    # mandatory edge. Ignoring extra optional pairs is a relaxation.
    states = {()}
    for b in packet:
        code = [access(frozenset((x,y))) for x,y in zip(b[t:],b[t+1:])]
        future = set()
        for i,a in enumerate(code):
            after = set()
            if i+1<len(code) and -1 in (a,code[i+1]) and -2 not in (a,code[i+1]):
                for state in states:
                    new = tuple(sorted(state+tuple(x for x in code[i:i+2] if x>=0)))
                    if all(new.count(v)<=quota[v] for v in set(new)):
                        after.add(new)
            states,future = (states if a!=-1 else set())|future,after
        if not states:
            return True
    return False


def tiny():
    tested = rejected = 0
    for b in itertools.product(range(4),repeat=6):
        if any(x==y for x,y in zip(b,b[1:])):
            continue
        p = [b]
        for k in (1,2):
            best,sets = independent_sets(p,0,k)
            if not best or best%2:
                continue
            stats,viable = tight(p,0,k,best)
            assert set(sets) == {frozenset(map(frozenset,row)) for row in stats['sets']}
            impossible = all(no_pairing(p,0,k,s) for s in sets)
            assert impossible == (not viable)
            minimum = min(len(changes) for n in range(6) for changes in itertools.combinations(range(1,6),n)
                          if max(Counter(v for e in {frozenset(b[i:i+2]) for i in range(5)
                          if i not in changes and i+1 not in changes} for v in e).values(),default=0)<=k)
            assert minimum >= best//2 + int(impossible)
            tested += 1
            rejected += impossible
    print('tiny',tested,rejected)
    return tested,rejected


def audit(packet,t,entry):
    start = time.process_time()
    k = entry['k']
    cost = entry['occurrences']['cost']
    m = (cost+1)//2
    stats = {}
    if k==26:
        stats, viable = tight(packet,t,k,cost)
        assert not viable
        best,sets = independent_sets(packet,t,k)
        assert best == cost
        assert set(sets) == {frozenset(map(frozenset,row)) for row in stats['sets']}
        assert all(no_pairing(packet,t,k,s) for s in sets)
        m += 1
    rep,edits = find(packet,t,k,m,300)
    altered = [b.copy() for b in packet]
    for j,i,x in edits:
        assert i>0 and x!=packet[j][i] and 0<=x<83
        altered[j][i] = x
    assert sum(x!=y for b,c in zip(packet,altered) for x,y in zip(b,c)) == m
    assert all(x!=y for b in altered for x,y in zip(b,b[1:]))
    assert max(recount(altered,t)[0])<=k
    proof = color(graph(altered,t),k)
    rows = complete(proof['classes'],83,True)
    assert all(sum(x==y for x,y in enumerate(row))==1 and
               all(row[row[x]]==x for x in range(83)) for row in rows)
    assert all(any(row[x]==y and row[y]==x for row in rows)
               for b in altered for x,y in zip(b[t:],b[t+1:]))
    assert time.process_time()-start<300
    print(t,k,m,rep,edits)
    return dict(k=k,minimum=m,rep=rep,edits=edits,tight=stats,**proof)


if __name__ == '__main__':
    start = time.perf_counter()
    packet = [r[1:] for r in read_csv()]
    margins = json.loads((OUT/'margins.json').read_text())
    save('edit',dict(tiny=tiny(),proofs=[[audit(packet,t,e) for e in entries if e['k']!=31]
                                        for t,entries in enumerate(margins)]))
    print('total',time.perf_counter()-start)
